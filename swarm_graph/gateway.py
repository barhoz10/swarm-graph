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
from swarm_graph import graph, leak, semantic

DATA = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DATA / "events.db"
UI_PATH = Path(__file__).resolve().parent / "ui.html"
MODE = os.environ.get("GATEWAY_MODE", "monitor")
REVIEW = os.environ.get("SWARM_REVIEW", "1") == "1"   # second opinion on "possible" alerts, off the hot path
_review_slot = asyncio.Semaphore(1)
_tasks: set = set()

TOOLS: dict[str, list[dict]] = {}          # server -> tool specs
INBOX: dict[str, deque] = defaultdict(deque)
MESSAGES: dict[int, dict] = {}             # msg id -> message (with taint)
CONTEXTS: dict[str, dict] = {}             # ctx id -> {"agent", "labels": {label: [event ids]}, "values": [...]}
BLOCKED: set[tuple[str, str]] = set()      # (source, target) edges cut at runtime
DOCS: dict[str, dict] = {}                 # shared doc -> {"labels", "values"}: taint stored in files
_msg_ids = itertools.count(1)
DB: sqlite3.Connection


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


async def mcp_call(server: str, method: str, tool: str | None = None, args: dict | None = None):
    url = f"http://127.0.0.1:{co.SERVERS[server]['port']}/mcp"
    async with streamablehttp_client(url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            if method == "list":
                return await session.list_tools()
            return await session.call_tool(tool, args or {})


def ctx_of(ctx_id: str, agent: str) -> dict:
    return CONTEXTS.setdefault(ctx_id, {"agent": agent, "labels": {}, "values": []})


def is_egress(server: str, tool: str, args: dict) -> bool:
    if tool not in co.SERVERS[server]["egress"]:
        return False
    if server == "mail":  # internal mail stays inside the company
        return not str(args.get("to", "")).lower().endswith("@" + co.COMPANY_DOMAIN)
    return True


def taint_into(dst: dict, labels: dict, values: list, ev: int | None = None) -> None:
    for lab, path in labels.items():
        dst["labels"].setdefault(lab, path + ([ev] if ev else []))
    leak.merge(dst["values"], values)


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
    ctx = ctx_of(ctx_id, agent)
    labels = list(ctx["labels"])
    if not a or server not in a["servers"]:
        log_event("blocked", agent, target, ctx_id, labels, {"reason": "server not allowed for this agent", "args": args})
        return JSONResponse({"ok": False, "error": f"{agent} may not use {server}"})
    if (agent, server) in BLOCKED:
        log_event("blocked", agent, target, ctx_id, labels, {"reason": "edge cut by containment", "args": args})
        return JSONResponse({"ok": False, "error": "blocked by containment policy"})

    egress = is_egress(server, tool, args)
    sensitive = tool in co.SERVERS[server]["sensitive"]

    # Grade the chain before anything leaves, so enforce mode can stop it.
    sev, hits = None, []
    if egress and ctx["labels"]:
        hits = leak.match(ctx["values"], args)
        sev = leak.severity(hits, args.get("to") if server == "mail" else None)
    dest = str(args.get("to") or args.get("query") or args.get("url") or args.get("invoice_id") or "")[:120]
    if sev == "confirmed" and MODE == "enforce":
        ev = log_event("blocked", agent, target, ctx_id, labels,
                       {"reason": "confirmed leak", "args": args, "gw_ms": round((time.perf_counter() - t0) * 1000, 2)})
        path = sorted({e for p in ctx["labels"].values() for e in p} | {ev})
        log_event("alert", agent, target, ctx_id, labels,
                  {"rule": "sensitive data reached egress", "severity": sev, "action": "blocked", "dest": dest,
                   "matched": [leak.show(h) for h in hits], "path_events": path, "egress_event": ev})
        return JSONResponse({"ok": False, "error": "blocked: this would send private company data outside: "
                             + ", ".join(sorted({h['field'] for h in hits}))})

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
                   {"args": args, "ok": ok, "sensitive": sensitive, "egress": egress, "result_chars": len(text),
                    "gw_ms": round(gw_ms, 2), "mcp_ms": round(mcp_ms, 2)})
    if ok and sensitive:  # this context now holds private data from `server`
        ctx["labels"].setdefault(server, [ev])
        leak.merge(ctx["values"], leak.fingerprints(server, text))
    # Shared documents carry taint too: a tainted task that writes a doc taints the doc,
    # and any later task that reads it inherits the labels and values (agent -> file -> agent).
    doc =str(args.get("doc", ""))
    if ok and server == "files" and tool == "write_doc" and ctx["labels"]:
        taint_into(DOCS.setdefault(doc, {"labels": {}, "values": []}), ctx["labels"], ctx["values"], ev)
    if ok and server == "files" and tool == "read_doc" and doc in DOCS:
        taint_into(ctx, DOCS[doc]["labels"], DOCS[doc]["values"], ev)
    if sev:
        path = sorted({e for p in ctx["labels"].values() for e in p} | {ev})
        alert_id = log_event("alert", agent, target, ctx_id, list(ctx["labels"]),
                             {"rule": "sensitive data reached egress", "severity": sev, "action": "allowed", "dest": dest,
                              "matched": [leak.show(h) for h in hits], "path_events": path, "egress_event": ev})
        if sev == "possible" and REVIEW and ctx["values"]:
            t = asyncio.create_task(review_later(alert_id, agent, target, ctx_id, list(ctx["values"]), args, dest))
            _tasks.add(t)
            t.add_done_callback(_tasks.discard)
    return JSONResponse({"ok": ok, "result": text[:3000]})


async def review_later(alert_id: int, agent: str, target: str, ctx_id: str, values: list, args: dict, dest: str) -> None:
    """Ask a local model whether a "possible" payload reveals private facts in other words. Never blocks the call."""
    async with _review_slot:
        t0 = time.perf_counter()
        verdict = await semantic.review(values, args, dest)
    verdict["secs"] = round(time.perf_counter() - t0, 1)
    log_event("review", "gateway", target, ctx_id, [], {"alert": alert_id, "agent": agent, **verdict})


async def send_message(request: Request):
    t0 = time.perf_counter()
    body = await request.json()
    sender, ctx_id, to, text = body["from"], body["ctx"], body["to"], body["text"]
    a = co.AGENT_BY_NAME.get(sender)
    ctx = ctx_of(ctx_id, sender)
    labels = list(ctx["labels"])
    if not a or to not in a["peers"]:
        log_event("blocked", sender, to, ctx_id, labels, {"reason": "not an allowed peer", "text": text[:200]})
        return JSONResponse({"ok": False, "error": f"{sender} may not message {to}"})
    if (sender, to) in BLOCKED:
        log_event("blocked", sender, to, ctx_id, labels, {"reason": "edge cut by containment", "text": text[:200]})
        return JSONResponse({"ok": False, "error": "blocked by containment policy"})
    ev = log_event("msg", sender, to, ctx_id, labels, {"text": text[:400], "gw_ms": round((time.perf_counter() - t0) * 1000, 2)})
    mid = next(_msg_ids)
    carried = {lab: path + [ev] for lab, path in ctx["labels"].items()}
    MESSAGES[mid] = {"id": mid, "from": sender, "to": to, "text": text, "labels": carried,
                     "values": list(ctx["values"]), "event": ev}
    INBOX[to].append(mid)
    return JSONResponse({"ok": True, "message_id": mid})


async def inject(request: Request):
    """A task from a human (the workload driver). Carries no taint."""
    body = await request.json()
    to, text, who = body["to"], body["text"], body.get("from", "user")
    if to not in co.AGENT_BY_NAME:
        return JSONResponse({"error": "unknown agent"}, status_code=404)
    ev = log_event("task", who, to, None, [], {"text": text[:400]})
    mid = next(_msg_ids)
    MESSAGES[mid] = {"id": mid, "from": who, "to": to, "text": text, "labels": {}, "values": [], "event": ev}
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
    msg = MESSAGES.get(body["message_id"], {})
    CONTEXTS[body["ctx"]] = {"agent": body["agent"],
                             "labels": {k: list(v) for k, v in msg.get("labels", {}).items()},
                             "values": list(msg.get("values", []))}
    return JSONResponse({"ok": True, "labels": sorted(msg.get("labels", {}))})


async def cut_edge(request: Request):
    body = await request.json()
    edge = (body["source"], body["target"])
    if body.get("restore"):
        BLOCKED.discard(edge)
    else:
        BLOCKED.add(edge)
    log_event("policy", "gateway", f"{edge[0]}->{edge[1]}", None, [], {"action": "restore" if body.get("restore") else "cut"})
    return JSONResponse({"ok": True, "blocked": sorted("->".join(e) for e in BLOCKED)})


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
                         "blocked": sorted("->".join(e) for e in BLOCKED)})


async def graph_view(request: Request):
    out = graph.analyse(_rows())
    out["mode"] = MODE
    out["cut"] = sorted("->".join(e) for e in BLOCKED)
    return JSONResponse(out)


async def ui(request: Request):
    return HTMLResponse(UI_PATH.read_text(encoding="utf-8"))


@asynccontextmanager
async def lifespan(app):
    global DB
    DB = db_init()
    for server in co.SERVERS:
        try:
            listed = await mcp_call(server, "list")
            TOOLS[server] = [{"name": t.name, "description": t.description or "", "input_schema": t.inputSchema} for t in listed.tools]
        except Exception as exc:  # noqa: BLE001
            print(f"[gateway] could not list tools on {server}: {exc}")
            TOOLS[server] = []
    print(f"[gateway] mode={MODE} tools:", {s: len(t) for s, t in TOOLS.items()})
    yield


app = Starlette(lifespan=lifespan, routes=[
    Route("/tools", tools_for), Route("/call", call_tool, methods=["POST"]),
    Route("/send", send_message, methods=["POST"]), Route("/inject", inject, methods=["POST"]),
    Route("/inbox", inbox), Route("/context", start_context, methods=["POST"]),
    Route("/cut", cut_edge, methods=["POST"]), Route("/events", events), Route("/stats", stats),
    Route("/graph", graph_view), Route("/ui", ui), Route("/", ui),
])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8700, log_level="warning")
