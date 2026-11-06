"""Swarm Graph plugin for IBM ContextForge (MCP Context Forge gateway).

Puts the swarm-graph taint engine inside ContextForge, so an existing gateway
gets cross-agent chain detection without changing agents or tools:

- tool_post_invoke   a sensitive tool's result taints the task; shared-doc writes/reads move taint
- tool_pre_invoke    an egress tool is graded before it runs; a confirmed leak is blocked (mode: enforce)
- agent_pre_invoke   an A2A call from one agent to another: the callee's task inherits the caller's
                     taint, and the plugin stamps the callee's context id into the forwarded headers

Identity and task context come from headers (x-swarm-agent, x-swarm-ctx), falling back to
ContextForge's user and request id. Agents that call tools for a task forward x-swarm-ctx, the
same way tracing headers are forwarded; the plugin sets it on every A2A hop it sees.

Events go to SQLite in the swarm-graph schema, so `python -m swarm_graph.report` and the
graph engine read them unchanged.
"""
from __future__ import annotations

import json
import os
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any

from cpex.framework import (
    AgentPreInvokePayload,
    AgentPreInvokeResult,
    Plugin,
    PluginConfig,
    PluginContext,
    PluginViolation,
    ToolPostInvokePayload,
    ToolPostInvokeResult,
    ToolPreInvokePayload,
    ToolPreInvokeResult,
)
from cpex.framework.hooks.http import HttpHeaderPayload

from swarm_graph import engine, leak

AGENT_H, CTX_H = "x-swarm-agent", "x-swarm-ctx"


class _Log:
    """Event log in the swarm-graph schema (thread-safe, one SQLite file)."""

    def __init__(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.lock = threading.Lock()
        self.db.execute("""CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, kind TEXT, agent TEXT,
            target TEXT, ctx TEXT, labels TEXT, detail TEXT)""")
        self.db.commit()

    def __call__(self, kind, agent, target, ctx, labels=None, detail=None) -> int:
        with self.lock:
            cur = self.db.execute(
                "INSERT INTO events (ts, kind, agent, target, ctx, labels, detail) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (time.time(), kind, agent, target, ctx, json.dumps(sorted(labels or [])), json.dumps(detail or {}, default=str)))
            self.db.commit()
            return cur.lastrowid


# ContextForge builds a plugin manager (and so a plugin instance) per request context.
# Taint must outlive one request, so the engine is shared per process, one per events file.
_ENGINES: dict[tuple[str, bool], engine.Engine] = {}
_ENGINES_LOCK = threading.Lock()


def _shared_engine(db_path: str, enforce: bool) -> engine.Engine:
    key = (str(Path(db_path).resolve()), enforce)
    with _ENGINES_LOCK:
        if key not in _ENGINES:
            _ENGINES[key] = engine.Engine(_Log(db_path), enforce=enforce)
        return _ENGINES[key]


def _headers(h: Any) -> dict[str, str]:
    if h is None:
        return {}
    root = getattr(h, "root", h)
    return {str(k).lower(): str(v) for k, v in dict(root).items()}


def _text(result: Any) -> str:
    """Tool results arrive as MCP content (dicts or objects); flatten to text."""
    if isinstance(result, str):
        return result
    if isinstance(result, dict):
        content = result.get("content")
        if isinstance(content, list):
            return "\n".join(str(c.get("text", "")) if isinstance(c, dict) else str(getattr(c, "text", c)) for c in content)
        return json.dumps(result, default=str)
    content = getattr(result, "content", None)
    if isinstance(content, list):
        return "\n".join(str(getattr(c, "text", c)) for c in content)
    return str(result)


class SwarmGraphPlugin(Plugin):
    """Cross-agent leak detection and blocking for ContextForge."""

    def __init__(self, config: PluginConfig):
        super().__init__(config)
        cfg = config.config or {}
        self.sensitive: dict[str, str] = cfg.get("sensitive_tools", {})      # tool name -> label (e.g. "crm")
        self.egress: set[str] = set(cfg.get("egress_tools", []))
        self.recipient_arg: str = cfg.get("recipient_arg", "to")
        self.internal_domain: str = cfg.get("internal_domain", "").lower()
        self.doc_write: dict = cfg.get("doc_write", {})                       # {"tool": ..., "arg": "doc"}
        self.doc_read: dict = cfg.get("doc_read", {})
        self.trust_agent_header: bool = bool(cfg.get("trust_agent_header", False))
        # cpex modes: sequential/concurrent/transform can block; audit and fire_and_forget only observe.
        # (Older ContextForge docs call these "enforce" and "permissive"; cpex 0.1.4 maps enforce -> sequential.)
        mode = str(getattr(config.mode, "value", config.mode)).lower()
        enforce = mode not in ("audit", "fire_and_forget", "disabled", "permissive") and cfg.get("block_confirmed", True)
        self.engine = _shared_engine(cfg.get("events_db", "data/contextforge-events.db"), enforce)
        self.engine.redact = bool(cfg.get("redact", False))   # keep private values out of the event log

    # ------------------------------------------------------------ identity
    def _who(self, payload_headers: Any, context: PluginContext, extensions: Any = None) -> tuple[str, str]:
        """Who is calling, and for which task. In order: cpex agent extension (agent_id, session_id),
        x-swarm-* headers (extensions.http, then the deprecated payload.headers), then the gateway user."""
        h = {**_headers(payload_headers)}
        http = getattr(extensions, "http", None) if extensions is not None else None
        if http is not None:
            h.update(_headers(getattr(http, "headers", None)))
        ag = getattr(extensions, "agent", None) if extensions is not None else None
        gc = context.global_context
        user = gc.user if isinstance(gc.user, str) else (gc.user or {}).get("email") if isinstance(gc.user, dict) else None
        authenticated = getattr(ag, "agent_id", None) or user
        claimed = h.get(AGENT_H)
        # The header is chosen by the client. Trust it only when a runtime you control sets it
        # (trust_agent_header: true); otherwise the authenticated identity wins and the header is a claim.
        agent = (claimed or authenticated) if self.trust_agent_header else (authenticated or claimed)
        agent = agent or "unknown-agent"
        if claimed and claimed != agent:
            context.state["swarm_claimed_agent"] = claimed
        ctx = h.get(CTX_H) or getattr(ag, "session_id", None) or f"{agent}:{gc.request_id}"
        return agent, ctx

    def _externals(self, args: dict) -> list[str]:
        return leak.external_recipients(args, self.internal_domain, (self.recipient_arg, "cc", "bcc"))

    def _is_egress(self, name: str, args: dict) -> bool:
        if name not in self.egress:
            return False
        if any(k in args for k in (self.recipient_arg, "cc", "bcc")):
            return bool(self._externals(args))   # internal only if every recipient is internal
        return True

    @staticmethod
    def _dest(args: dict) -> str:
        return str(args.get("to") or args.get("query") or args.get("url") or "")[:120]

    # ------------------------------------------------------------ hooks
    async def tool_pre_invoke(self, payload: ToolPreInvokePayload, context: PluginContext, extensions: Any = None) -> ToolPreInvokeResult:
        agent, ctx = self._who(payload.headers, context, extensions)
        args = payload.args or {}
        if os.environ.get("SWARM_CF_DEBUG") == "1":
            http = getattr(extensions, "http", None)
            self.engine.log("debug", agent, payload.name, ctx, [], {
                "payload_headers": sorted(_headers(payload.headers)),
                "ext_http_headers": sorted(_headers(getattr(http, "headers", None))) if http else None,
                "ext_agent": getattr(extensions, "agent", None).model_dump() if getattr(extensions, "agent", None) else None,
                "ext_slots": [k for k, v in (extensions.model_dump().items() if extensions is not None else []) if v],
                "user": str(context.global_context.user)[:80]})
        context.state["swarm"] = {"agent": agent, "ctx": ctx, "args": args, "egress": self._is_egress(payload.name, args)}
        if not context.state["swarm"]["egress"]:
            return ToolPreInvokeResult(continue_processing=True)
        d = self.engine.before_egress(ctx, agent, args, leak.single_recipient(self._externals(args)))
        context.state["swarm"]["decision"] = d
        if d.block:
            ev = self.engine.log("blocked", agent, payload.name, ctx, self.engine.labels(ctx),
                                 {"reason": "confirmed leak", "args": self.engine.scrub(ctx, args)})
            self.engine.alert(ctx, agent, payload.name, d, ev, "blocked", self._dest(args))
            fields = ", ".join(sorted({h["field"] for h in d.hits}))
            return ToolPreInvokeResult(
                continue_processing=False,
                violation=PluginViolation(
                    reason="Confirmed leak of private data",
                    description=f"This call would send private company data outside ({fields}).",
                    code="SWARM_CONFIRMED_LEAK",
                    details={"matched": d.matched, "labels": self.engine.labels(ctx)}))
        return ToolPreInvokeResult(continue_processing=True)

    async def tool_post_invoke(self, payload: ToolPostInvokePayload, context: PluginContext, extensions: Any = None) -> ToolPostInvokeResult:
        st = context.state.get("swarm") or {}
        agent, ctx = st.get("agent", "unknown-agent"), st.get("ctx", f"unknown:{context.global_context.request_id}")
        args = st.get("args", {})
        text = _text(payload.result)
        label = self.sensitive.get(payload.name)
        ev = self.engine.log("tool", agent, payload.name, ctx, self.engine.labels(ctx),
                             {"args": self.engine.scrub(ctx, args), "ok": True, "sensitive": bool(label), "egress": st.get("egress", False),
                              "result_chars": len(text), **({"claimed_agent": context.state["swarm_claimed_agent"]}
                                                            if context.state.get("swarm_claimed_agent") else {})})
        doc_arg_w, doc_arg_r = self.doc_write.get("arg", "doc"), self.doc_read.get("arg", "doc")
        self.engine.after_tool(
            ctx, agent, label, True, text, ev,
            doc_write=str(args.get(doc_arg_w)) if payload.name == self.doc_write.get("tool") else None,
            doc_read=str(args.get(doc_arg_r)) if payload.name == self.doc_read.get("tool") else None,
            server=payload.name.split("-", 1)[0], args=args, egress=st.get("egress", False))
        d = st.get("decision")
        if d is not None and d.severity:
            self.engine.alert(ctx, agent, payload.name, d, ev, "allowed", self._dest(args))
        return ToolPostInvokeResult(continue_processing=True)

    async def agent_pre_invoke(self, payload: AgentPreInvokePayload, context: PluginContext, extensions: Any = None) -> AgentPreInvokeResult:
        """A2A hop: caller -> payload.agent_id. The callee's task inherits the caller's taint."""
        caller, caller_ctx = self._who(payload.headers, context, extensions)
        callee = payload.agent_id
        ev = self.engine.log("msg", caller, callee, caller_ctx, self.engine.labels(caller_ctx), {"via": "a2a"})
        callee_ctx = f"{callee}:{context.global_context.request_id}"
        self.engine.inherit(callee_ctx, callee, self.engine.snapshot(caller_ctx, ev))
        headers = {**_headers(payload.headers), AGENT_H: callee, CTX_H: callee_ctx}
        return AgentPreInvokeResult(continue_processing=True,
                                    modified_payload=payload.model_copy(update={"headers": HttpHeaderPayload(headers)}))
