"""Swarm Graph guardrail for Lasso's open-source MCP gateway (pip install mcp-gateway).

Lasso's gateway is a local stdio proxy: a desktop client (Cursor, Claude Desktop) launches it
once, and it launches and proxies every MCP server in its mcp.json. All those servers serve one
client session, so the whole gateway process is one task context: a read from one server and an
egress through another are one chain.

- process_request   an egress tool is graded before it runs; a confirmed leak returns None (blocked)
- process_response  a sensitive tool's result taints the session; shared-doc writes/reads move taint

Config: env SWARM_LASSO_CONFIG = path to a JSON file (Lasso passes plugins an empty config):
  {"sensitive": {"hr": ["payroll_summary", "get_employee"]}, "egress": {"mail": ["send_email"], "web": ["web_search"]},
   "internal_domain": "acme.example", "recipient_arg": "to", "doc_write": {"files": ["write_doc", "doc"]},
   "doc_read": {"files": ["read_doc", "doc"]}, "events_db": "data/lasso-events.db", "enforce": true, "redact": false}
"""
from __future__ import annotations

import json
import os
import socket
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any

from mcp_gateway.plugins.base import GuardrailPlugin, PluginContext
from mcp_gateway.plugins.manager import register_plugin

from swarm_graph import engine, leak


class _Log:
    def __init__(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.lock = threading.Lock()
        self.db.execute("""CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, kind TEXT,
                           agent TEXT, target TEXT, ctx TEXT, labels TEXT, detail TEXT)""")
        self.db.commit()

    def __call__(self, kind, agent, target, ctx, labels=None, detail=None) -> int:
        with self.lock:
            cur = self.db.execute("INSERT INTO events (ts, kind, agent, target, ctx, labels, detail) VALUES (?, ?, ?, ?, ?, ?, ?)",
                                  (time.time(), kind, agent, target, ctx, json.dumps(sorted(labels or [])), json.dumps(detail or {}, default=str)))
            self.db.commit()
            return cur.lastrowid


def _text(resp: Any) -> str:
    content = getattr(resp, "content", None)
    if content is None and isinstance(resp, dict):
        content = resp.get("content")
    if isinstance(content, list):
        return "\n".join(str(getattr(c, "text", None) or (c.get("text") if isinstance(c, dict) else "")) for c in content)
    return str(resp)


@register_plugin
class SwarmGraphGuardrail(GuardrailPlugin):
    plugin_name = "swarm-graph"

    def load(self, config: dict | None = None) -> None:
        path = os.environ.get("SWARM_LASSO_CONFIG")
        cfg = {**(json.loads(Path(path).read_text()) if path else {}), **(config or {})}
        self.sensitive = {s: set(t) for s, t in cfg.get("sensitive", {}).items()}
        self.egress = {s: set(t) for s, t in cfg.get("egress", {}).items()}
        self.internal = cfg.get("internal_domain", "").lower()
        self.recipient_arg = cfg.get("recipient_arg", "to")
        self.doc_write = cfg.get("doc_write", {})
        self.doc_read = cfg.get("doc_read", {})
        self.engine = engine.Engine(_Log(cfg.get("events_db", "data/lasso-events.db")),
                                    enforce=cfg.get("enforce", True), redact=cfg.get("redact", False))
        host = socket.gethostname().split(".")[0]
        self.agent = os.environ.get("SWARM_AGENT", f"lasso:{host}")
        self.ctx = os.environ.get("SWARM_CTX", f"{host}:{os.getpid()}")   # one gateway process = one client session
        self.pending: dict[str, list] = {}

    @staticmethod
    def _key(c: PluginContext) -> str:
        return f"{c.server_name}/{c.capability_name}/{json.dumps(c.arguments or {}, sort_keys=True, default=str)}"

    def _externals(self, args: dict) -> list[str]:
        return leak.external_recipients(args, self.internal, (self.recipient_arg, "cc", "bcc"))

    def _is_egress(self, server: str, tool: str, args: dict) -> bool:
        if tool not in self.egress.get(server, set()):
            return False
        if any(k in args for k in (self.recipient_arg, "cc", "bcc")):
            return bool(self._externals(args))   # internal only if every recipient is internal
        return True

    def process_request(self, c: PluginContext) -> dict | None:
        if c.capability_type != "tool":
            return c.arguments
        args = c.arguments or {}
        target = f"{c.server_name}.{c.capability_name}"
        egress = self._is_egress(c.server_name, c.capability_name, args)
        d = self.engine.before_egress(self.ctx, self.agent, args, leak.single_recipient(self._externals(args))) if egress else engine.Decision()
        if d.block:
            ev = self.engine.log("blocked", self.agent, target, self.ctx, self.engine.labels(self.ctx),
                                 {"reason": "confirmed leak", "args": self.engine.scrub(self.ctx, args), "via": "lasso"})
            self.engine.alert(self.ctx, self.agent, target, d, ev, "blocked", str(args.get(self.recipient_arg) or args.get("query") or ""))
            return None   # Lasso raises "Request blocked by gateway policy"
        self.pending.setdefault(self._key(c), []).append((d, egress))
        return c.arguments

    def process_response(self, c: PluginContext) -> Any:
        if c.capability_type != "tool":
            return c.response
        args = c.arguments or {}
        d, egress = (self.pending.get(self._key(c)) or [(engine.Decision(), False)]).pop(0)
        target = f"{c.server_name}.{c.capability_name}"
        text = _text(c.response)
        sensitive = c.capability_name in self.sensitive.get(c.server_name, set())
        ev = self.engine.log("tool", self.agent, target, self.ctx, self.engine.labels(self.ctx),
                             {"args": self.engine.scrub(self.ctx, args), "ok": True, "sensitive": sensitive, "egress": egress,
                              "result_chars": len(text), "via": "lasso"})
        dw, dr = self.doc_write.get(c.server_name), self.doc_read.get(c.server_name)
        self.engine.after_tool(self.ctx, self.agent, c.server_name if sensitive else None, True, text, ev,
                               doc_write=str(args.get(dw[1])) if dw and c.capability_name == dw[0] else None,
                               doc_read=str(args.get(dr[1])) if dr and c.capability_name == dr[0] else None,
                               server=c.server_name, args=args, egress=egress)
        if d.severity:
            self.engine.alert(self.ctx, self.agent, target, d, ev, "allowed", str(args.get(self.recipient_arg) or args.get("query") or ""))
        return c.response
