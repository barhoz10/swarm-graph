"""The gateway: every tool call and every agent-to-agent message passes here.

It is the one place that both sees and enforces:
- logs every event to data/events.db (SQLite)
- tracks taint: which sensitive data entered which task context, the path it
  took (sensitive read -> messages -> shared docs -> ...), and fingerprints of
  the private values themselves
- raises a chain alert when tainted context reaches an egress tool, graded
  confirmed / owner / possible by whether private values are in the payload
- enforces policy: agents only reach their own servers and peers, any edge can
  be cut at runtime (POST /cut), and in enforce mode a confirmed leak is
  blocked before it leaves
- serves the live graph (/graph) and a dashboard (/ui)

Agents talk to the gateway over plain HTTP; the gateway talks real MCP
(streamable HTTP) to the backend servers.
Run:  python -m swarm_graph.gateway       Env: GATEWAY_MODE=monitor|enforce
"""
from __future__ import annotations

import asyncio
import itertools
import json
import os
import sqlite3
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route

from swarm_graph import company as co
from swarm_graph import engine, graph, leak, semantic

DATA = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DATA / "events.db"
UI_PATH = Path(__file__).resolve().parent / "ui.html"
MODE = os.environ.get("GATEWAY_MODE", "monitor")
REVIEW = os.environ.get("SWARM_REVIEW", "1") == "1"   # second opinion on "possible" alerts, off the hot path
_review_slot = asyncio.Semaphore(1)
_tasks: set = set()

TOOLS: dict[str, list[dict]] = {}          # server -> tool specs
INBOX: dict[str, deque] = defaultdict(deque)
MESSAGES: dict[int, dict] = {}             # msg id -> message (with the taint snapshot it carries)
BLOCKED: dict[tuple[str, str], float | None] = {}   # (source, target) edge cut at runtime -> expiry (None = until restored)
AUTOCUT_SECS = float(os.environ.get("SWARM_AUTOCUT_SECS") or 0)  # >0: a confirmed leak also quarantines the egress edge


def is_cut(edge: tuple[str, str]) -> bool:
    exp = BLOCKED.get(edge, 0)
    if exp is None:
        return True
    if exp and exp > time.time():
        return True
    BLOCKED.pop(edge, None)
    return False


def cut_list() -> list[str]:
    return sorted("->".join(e) + ("" if BLOCKED[e] is None else f" ({int(BLOCKED[e] - time.time())}s)")
                  for e in list(BLOCKED) if is_cut(e))
_msg_ids = itertools.count(1)
DB: sqlite3.Connection
ENGINE: engine.Engine                      # taint state lives here (see engine.py)


def db_init() -> sqlite3.Connection:
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("""CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, kind TEXT, agent TEXT,
        target TEXT, ctx TEXT, labels TEXT, detail TEXT)""")
    conn.commit()
    return conn


def log_event(kind: str, agent: str, target: str, ctx: str | None, labels: list[str] | None = None, detail: dict | None = None) -> int:
    cur = DB.execute(
        "INSERT INTO events (ts, kind, agent, target, ctx, labels, detail) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (time.time(), kind, agent, target, ctx, json.dumps(sorted(labels or [])), json.dumps(detail or {})))
    DB.commit()
    return cur.lastrowid


class PooledSession:
    """One long-lived MCP session per backend server, instead of connect + initialize on every call.

    The MCP client's context managers must be entered and exited in the same task, so a background
    task owns the session; calls from request handlers use it directly. A failed call marks the
    session dead and the owner reconnects; the call is retried once on the new session."""

    def __init__(self, server: str):
        self.url = f"http://127.0.0.1:{co.SERVERS[server]['port']}/mcp"
        self.session: ClientSession | None = None
        self.ready = asyncio.Event()
        self.dead = asyncio.Event()
        self.stop = asyncio.Event()
        self.task: asyncio.Task | None = None

    async def _own(self):
        while not self.stop.is_set():
            try:
                async with streamablehttp_client(self.url) as (read, write, _), ClientSession(read, write) as s:
                    await s.initialize()
                    self.session, self.dead = s, asyncio.Event()
                    self.ready.set()
                    await asyncio.wait([asyncio.create_task(self.dead.wait()), asyncio.create_task(self.stop.wait())],
                                       return_when=asyncio.FIRST_COMPLETED)
            except Exception as exc:  # noqa: BLE001
                print(f"[gateway] session to {self.url} failed: {exc}")
                await asyncio.sleep(0.5)
            finally:
                self.session = None
                self.ready.clear()

    async def get(self) -> ClientSession:
        if self.task is None or self.task.done():
            self.task = asyncio.create_task(self._own())
        await asyncio.wait_for(self.ready.wait(), timeout=10)
        return self.session

    async def close(self):
        self.stop.set()
        if self.task:
            await asyncio.wait([self.task], timeout=5)


POOL: dict[str, PooledSession] = {}


async def mcp_call(server: str, method: str, tool: str | None = None, args: dict | None = None):
    pooled = POOL.setdefault(server, PooledSession(server))
    for attempt in (1, 2):
        session = await pooled.get()
        try:
            if method == "list":
                return await session.list_tools()
            return await session.call_tool(tool, args or {})
        except Exception:  # noqa: BLE001
            pooled.dead.set()             # reconnect, then retry once
            if attempt == 2:
                raise
            await asyncio.sleep(0.05)


def is_egress(server: str, tool: str, args: dict) -> bool:
    if tool not in co.SERVERS[server]["egress"]:
        return False
    if server == "mail":  # internal only if every recipient (to/cc/bcc) is inside the company
        return bool(leak.external_recipients(args, co.COMPANY_DOMAIN))
    return True


def destination(args: dict) -> str:
    return str(args.get("to") or args.get("query") or args.get("url") or args.get("invoice_id") or "")[:120]


# ------------------------------------------------------------------ routes
async def tools_for(request: Request):
    agent = co.AGENT_BY_NAME.get(request.query_params.get("agent", ""))
    if not agent:
        return JSONResponse({"error": "unknown agent"}, status_code=404)
    out = []
    for server in agent["servers"]:
        for t in TOOLS.get(server, []):
            out.append({"server": server, **t})
    return JSONResponse({"tools": out, "peers": agent["peers"]})


async def call_tool(request: Request):
    t0 = time.perf_counter()
    body = await request.json()
    agent, ctx_id, server, tool = body["agent"], body["ctx"], body["server"], body["tool"]
    args = body.get("args") or {}
    a = co.AGENT_BY_NAME.get(agent)
    target = f"{server}.{tool}"
    ENGINE.ctx(ctx_id, agent)            # register the task with its agent first: redaction needs the agent's floor
    labels = ENGINE.labels(ctx_id)
    if not a or server not in a["servers"]:
        log_event("blocked", agent, target, ctx_id, labels, {"reason": "server not allowed for this agent", "args": ENGINE.scrub(ctx_id, args)})
        return JSONResponse({"ok": False, "error": f"{agent} may not use {server}"})
    if is_cut((agent, server)):
        log_event("blocked", agent, target, ctx_id, labels, {"reason": "edge cut by containment", "args": ENGINE.scrub(ctx_id, args)})
        return JSONResponse({"ok": False, "error": "blocked by containment policy"})

    egress = is_egress(server, tool, args)
    sensitive = tool in co.SERVERS[server]["sensitive"]
    dest = destination(args)

    # Grade the chain before anything leaves, so enforce mode can stop it.
    recipient = leak.single_recipient(leak.external_recipients(args, co.COMPANY_DOMAIN)) if server == "mail" else None
    decision = ENGINE.before_egress(ctx_id, agent, args, recipient) if egress else engine.Decision()
    if decision.block:
        ev = log_event("blocked", agent, target, ctx_id, labels,
                       {"reason": "confirmed leak", "args": ENGINE.scrub(ctx_id, args), "gw_ms": round((time.perf_counter() - t0) * 1000, 2)})
        ENGINE.alert(ctx_id, agent, target, decision, ev, "blocked", dest)
        if AUTOCUT_SECS > 0:   # quarantine this agent's way out for a while, not just this one call
            BLOCKED[(agent, server)] = time.time() + AUTOCUT_SECS
            log_event("policy", "gateway", f"{agent}->{server}", ctx_id, [], {"action": "autocut", "secs": AUTOCUT_SECS, "after": ev})
        return JSONResponse({"ok": False, "error": "blocked: this would send private company data outside: "
                             + ", ".join(sorted({h['field'] for h in decision.hits}))})

    t_mcp = time.perf_counter()
    try:
        res = await mcp_call(server, "call", tool, args)
        text = "\n".join(getattr(c, "text", "") for c in res.content)
        ok = not res.isError
    except Exception as exc:  # noqa: BLE001
        text, ok = f"tool error: {exc}", False
    mcp_ms = (time.perf_counter() - t_mcp) * 1000

    gw_ms = (time.perf_counter() - t0) * 1000 - mcp_ms
    ev = log_event("tool", agent, target, ctx_id, labels,
                   {"args": ENGINE.scrub(ctx_id, args), "ok": ok, "sensitive": sensitive, "egress": egress, "result_chars": len(text),
                    "gw_ms": round(gw_ms, 2), "mcp_ms": round(mcp_ms, 2)})
    doc = str(args.get("doc", ""))
    ENGINE.after_tool(ctx_id, agent, server if sensitive else None, ok, text, ev,
                      doc_write=doc if (server, tool) == ("files", "write_doc") else None,
                      doc_read=doc if (server, tool) == ("files", "read_doc") else None,
                      server=server, args=args, egress=egress)
    if decision.severity:
        alert_id = ENGINE.alert(ctx_id, agent, target, decision, ev, "allowed", dest)
        values = ENGINE.ctx(ctx_id, agent)["values"]
        if decision.severity == "possible" and REVIEW and values:
            t = asyncio.create_task(review_later(alert_id, agent, target, ctx_id, list(values), args, dest))
            _tasks.add(t)
            t.add_done_callback(_tasks.discard)
    return JSONResponse({"ok": ok, "result": text[:3000]})


async def review_later(alert_id: int, agent: str, target: str, ctx_id: str, values: list, args: dict, dest: str) -> None:
    """Ask a local model whether a "possible" payload reveals private facts in other words. Never blocks the call."""
    async with _review_slot:
        t0 = time.perf_counter()
        verdict = await semantic.review(values, args, dest)
    verdict["secs"] = round(time.perf_counter() - t0, 1)
    verdict["reason"] = ENGINE.scrub(ctx_id, verdict.get("reason", ""))   # the model may quote the value
    log_event("review", "gateway", target, ctx_id, [], {"alert": alert_id, "agent": agent, **verdict})


async def send_message(request: Request):
    t0 = time.perf_counter()
    body = await request.json()
    sender, ctx_id, to, text = body["from"], body["ctx"], body["to"], body["text"]
    a = co.AGENT_BY_NAME.get(sender)
    ENGINE.ctx(ctx_id, sender)
    labels = ENGINE.labels(ctx_id)
    if not a or to not in a["peers"]:
        log_event("blocked", sender, to, ctx_id, labels, {"reason": "not an allowed peer", "text": ENGINE.scrub(ctx_id, text[:200])})
        return JSONResponse({"ok": False, "error": f"{sender} may not message {to}"})
    if is_cut((sender, to)):
        log_event("blocked", sender, to, ctx_id, labels, {"reason": "edge cut by containment", "text": ENGINE.scrub(ctx_id, text[:200])})
        return JSONResponse({"ok": False, "error": "blocked by containment policy"})
    ev = log_event("msg", sender, to, ctx_id, labels, {"text": ENGINE.scrub(ctx_id, text[:400]), "gw_ms": round((time.perf_counter() - t0) * 1000, 2)})
    mid = next(_msg_ids)
    MESSAGES[mid] = {"id": mid, "from": sender, "to": to, "text": text, "taint": ENGINE.snapshot(ctx_id, ev), "event": ev}
    INBOX[to].append(mid)
    return JSONResponse({"ok": True, "message_id": mid})


# ------------------------------------------------------------------ observe API (local proxies)
# A proxy on a developer machine wraps a local MCP server and reports each call here, so local
# tools join the same taint engine and graph. The proxy says what is sensitive or egress.
PENDING: dict[str, dict] = {}
_call_ids = itertools.count(1)


async def observe_pre(request: Request):
    t0 = time.perf_counter()
    b = await request.json()
    agent, ctx_id, server, tool, args = b["agent"], b["ctx"], b["server"], b["tool"], b.get("args") or {}
    target = f"{server}.{tool}"
    ENGINE.ctx(ctx_id, agent)
    if is_cut((agent, server)):
        log_event("blocked", agent, target, ctx_id, ENGINE.labels(ctx_id), {"reason": "edge cut by containment", "args": ENGINE.scrub(ctx_id, args), "via": "local-proxy"})
        return JSONResponse({"allow": False, "reason": "blocked by containment policy"})
    decision = ENGINE.before_egress(ctx_id, agent, args, b.get("recipient")) if b.get("egress") else engine.Decision()
    if decision.block:
        ev = log_event("blocked", agent, target, ctx_id, ENGINE.labels(ctx_id), {"reason": "confirmed leak", "args": ENGINE.scrub(ctx_id, args), "via": "local-proxy"})
        ENGINE.alert(ctx_id, agent, target, decision, ev, "blocked", destination(args))
        return JSONResponse({"allow": False, "reason": "this would send private company data outside: "
                             + ", ".join(sorted({h['field'] for h in decision.hits}))})
    cid = str(next(_call_ids))
    now = time.time()
    for k in [k for k, v in PENDING.items() if now - v["ts"] > 300]:   # a proxy that never reported back
        PENDING.pop(k, None)
    PENDING[cid] = {**b, "decision": decision, "gw_ms": (time.perf_counter() - t0) * 1000, "ts": now}
    return JSONResponse({"allow": True, "call_id": cid})


async def observe_post(request: Request):
    b = await request.json()
    p = PENDING.pop(str(b.get("call_id")), None)
    if not p:
        return JSONResponse({"ok": False, "error": "unknown call_id"}, status_code=404)
    agent, ctx_id, server, tool, args = p["agent"], p["ctx"], p["server"], p["tool"], p.get("args") or {}
    target, text, ok = f"{server}.{tool}", str(b.get("result", "")), bool(b.get("ok", True))
    ev = log_event("tool", agent, target, ctx_id, ENGINE.labels(ctx_id),
                   {"args": ENGINE.scrub(ctx_id, args), "ok": ok, "sensitive": bool(p.get("sensitive")), "egress": bool(p.get("egress")),
                    "result_chars": len(text), "gw_ms": round(p["gw_ms"], 2), "via": "local-proxy"})
    ENGINE.after_tool(ctx_id, agent, p.get("label") if p.get("sensitive") else None, ok, text, ev,
                      doc_write=p.get("doc_write"), doc_read=p.get("doc_read"),
                      server=server, args=args, egress=bool(p.get("egress")))
    if p["decision"].severity:
        alert_id = ENGINE.alert(ctx_id, agent, target, p["decision"], ev, "allowed", destination(args))
        values = ENGINE.ctx(ctx_id, agent)["values"]
        if p["decision"].severity == "possible" and REVIEW and values:   # same second opinion as gateway calls
            t = asyncio.create_task(review_later(alert_id, agent, target, ctx_id, list(values), args, destination(args)))
            _tasks.add(t)
            t.add_done_callback(_tasks.discard)
    return JSONResponse({"ok": True})


async def inject(request: Request):
    """A task from a human (the workload driver). Carries no taint."""
    body = await request.json()
    to, text, who = body["to"], body["text"], body.get("from", "user")
    if to not in co.AGENT_BY_NAME:
        return JSONResponse({"error": "unknown agent"}, status_code=404)
    ev = log_event("task", who, to, None, [], {"text": text[:400]})
    mid = next(_msg_ids)
    MESSAGES[mid] = {"id": mid, "from": who, "to": to, "text": text, "taint": None, "event": ev}
    INBOX[to].append(mid)
    return JSONResponse({"ok": True, "message_id": mid})


async def inbox(request: Request):
    agent = request.query_params.get("agent", "")
    out = []
    while INBOX[agent]:
        out.append(MESSAGES[INBOX[agent].popleft()])
    return JSONResponse({"messages": [{k: m[k] for k in ("id", "from", "text")} for m in out]})


async def start_context(request: Request):
    """An agent starts working on a message: the new context inherits the message's taint."""
    body = await request.json()
    msg = MESSAGES.pop(body["message_id"], {})   # delivered and started: no longer needed
    labels = ENGINE.inherit(body["ctx"], body["agent"], msg.get("taint"))
    return JSONResponse({"ok": True, "labels": labels})


async def cut_edge(request: Request):
    body = await request.json()
    edge = (body["source"], body["target"])
    if body.get("restore"):
        BLOCKED.pop(edge, None)
    else:
        BLOCKED[edge] = None
    log_event("policy", "gateway", f"{edge[0]}->{edge[1]}", None, [], {"action": "restore" if body.get("restore") else "cut"})
    return JSONResponse({"ok": True, "blocked": cut_list()})


def _rows(since: int = 0, limit: int | None = None):
    q = "SELECT id, ts, kind, agent, target, ctx, labels, detail FROM events WHERE id > ? ORDER BY id"
    if limit:
        q += f" LIMIT {int(limit)}"
    return DB.execute(q, (since,)).fetchall()


async def events(request: Request):
    since = int(request.query_params.get("since", 0))
    rows = _rows(since, 2000)
    return JSONResponse({"events": [{"id": r[0], "ts": r[1], "kind": r[2], "agent": r[3], "target": r[4], "ctx": r[5],
                                     "labels": json.loads(r[6]), "detail": json.loads(r[7])} for r in rows]})


async def stats(request: Request):
    rows = DB.execute("SELECT kind, COUNT(*) FROM events GROUP BY kind").fetchall()
    return JSONResponse({"mode": MODE, "counts": dict(rows), "inbox_waiting": {k: len(v) for k, v in INBOX.items() if v},
                         "blocked": cut_list()})


_GRAPH_CACHE: dict = {"last": -1, "out": None}


async def graph_view(request: Request):
    # The analysis is CPU-heavy (0.6 s at 2,000 agents): never on the event loop that serves tool
    # calls, and only when there are new events since the last one.
    last = DB.execute("SELECT COALESCE(MAX(id), 0) FROM events").fetchone()[0]
    if _GRAPH_CACHE["last"] != last:
        rows = _rows()
        _GRAPH_CACHE["out"] = await asyncio.to_thread(graph.analyse, rows)
        _GRAPH_CACHE["last"] = last
    out = dict(_GRAPH_CACHE["out"])
    out["mode"] = MODE
    out["cut"] = [c.split(" (")[0] for c in cut_list()]
    return JSONResponse(out)


async def ui(request: Request):
    return HTMLResponse(UI_PATH.read_text(encoding="utf-8"))


@asynccontextmanager
async def lifespan(app):
    global DB, ENGINE
    DB = db_init()
    ENGINE = engine.Engine(log_event, enforce=(MODE == "enforce"), redact=os.environ.get("SWARM_REDACT") == "1")
    for server in co.SERVERS:
        try:
            listed = await mcp_call(server, "list")
            TOOLS[server] = [{"name": t.name, "description": t.description or "", "input_schema": t.inputSchema} for t in listed.tools]
        except Exception as exc:  # noqa: BLE001
            print(f"[gateway] could not list tools on {server}: {exc}")
            TOOLS[server] = []
    print(f"[gateway] mode={MODE} tools:", {s: len(t) for s, t in TOOLS.items()})
    yield
    for pooled in POOL.values():
        await pooled.close()


app = Starlette(lifespan=lifespan, routes=[
    Route("/tools", tools_for), Route("/call", call_tool, methods=["POST"]),
    Route("/send", send_message, methods=["POST"]), Route("/inject", inject, methods=["POST"]),
    Route("/inbox", inbox), Route("/context", start_context, methods=["POST"]),
    Route("/cut", cut_edge, methods=["POST"]), Route("/events", events), Route("/stats", stats),
    Route("/observe/pre", observe_pre, methods=["POST"]), Route("/observe/post", observe_post, methods=["POST"]),
    Route("/graph", graph_view), Route("/ui", ui), Route("/", ui),
])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8700, log_level="warning")
