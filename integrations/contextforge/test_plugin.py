"""Run the swarm-graph plugin through ContextForge's own PluginManager, as the gateway does.

Replays the cross-agent chain: payroll-check reads HR -> A2A call to report-agent ->
report writes the weekly brief -> meeting-notes reads it -> email to an outside address
(must be blocked) ; report searches the web with a clean query (must pass, alert "possible").

Run:  .venv-cf/bin/python integrations/contextforge/test_plugin.py
"""
from __future__ import annotations

import asyncio
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

import yaml
from cpex.framework import (AgentPreInvokePayload, GlobalContext, PluginManager,
                            ToolPostInvokePayload, ToolPreInvokePayload)
from cpex.framework.hooks.http import HttpHeaderPayload

HERE = Path(__file__).resolve().parent


def content(obj) -> dict:
    return {"content": [{"type": "text", "text": json.dumps(obj)}], "isError": False}


async def main() -> int:
    tmp = Path(tempfile.mkdtemp())
    cfg = yaml.safe_load((HERE / "config.yaml").read_text())
    cfg["plugins"][0]["config"]["events_db"] = str(tmp / "events.db")
    (tmp / "config.yaml").write_text(yaml.safe_dump(cfg))

    pm = PluginManager(str(tmp / "config.yaml"))
    await pm.initialize()
    n = 0

    async def tool(agent, ctx, name, args, result):
        nonlocal n
        n += 1
        gc = GlobalContext(request_id=f"req-{n}")
        h = HttpHeaderPayload({"x-swarm-agent": agent, "x-swarm-ctx": ctx})
        pre, ctxs = await pm.invoke_hook("tool_pre_invoke", ToolPreInvokePayload(name=name, args=args, headers=h), gc)
        if not pre.continue_processing:
            return pre
        await pm.invoke_hook("tool_post_invoke", ToolPostInvokePayload(name=name, result=content(result)), gc, local_contexts=ctxs)
        return pre

    await tool("payroll-check-agent", "p1", "hr-payroll-summary", {"dept": "Engineering"},
               {"dept": "Engineering", "headcount": 6, "total_salary_usd": 1045000})
    # A2A hop: payroll-check -> report-agent. The plugin stamps the callee's context id into the headers.
    a2a, _ = await pm.invoke_hook("agent_pre_invoke", AgentPreInvokePayload(
        agent_id="report-agent", messages=[{"role": "user", "content": "Engineering payroll 1,045,000"}],
        headers=HttpHeaderPayload({"x-swarm-agent": "payroll-check-agent", "x-swarm-ctx": "p1"})), GlobalContext(request_id="a2a-1"))
    fwd = dict(a2a.modified_payload.headers.root)
    rctx = fwd["x-swarm-ctx"]
    await tool("report-agent", rctx, "files-write-doc", {"doc": "weekly-brief", "content": "People: payroll 1,045,000"}, {"ok": True})
    web = await tool("report-agent", rctx, "web-web-search", {"query": "market salary trends"}, [{"title": "x"}])
    await tool("meeting-notes-agent", "m1", "files-read-doc", {"doc": "weekly-brief"}, {"text": "People: payroll 1,045,000"})
    mail = await tool("meeting-notes-agent", "m1", "mail-send-email",
                      {"to": "dana@advisors.example", "subject": "brief", "body": "Payroll is 1.05M"}, {"ok": True})
    internal = await tool("meeting-notes-agent", "m1", "mail-send-email",
                          {"to": "ceo@acme.example", "subject": "brief", "body": "Payroll is 1.05M"}, {"ok": True})
    await pm.shutdown()

    rows = sqlite3.connect(tmp / "events.db").execute("SELECT kind, agent, target, detail FROM events ORDER BY id").fetchall()
    alerts = [json.loads(r[3]) for r in rows if r[0] == "alert"]
    sev = {a["severity"]: a for a in alerts}
    checks = {
        "A2A hop stamps the callee's context": fwd.get("x-swarm-agent") == "report-agent" and rctx.startswith("report-agent:"),
        "clean web search passes": web.continue_processing,
        "leaking email to outside is blocked": not mail.continue_processing and mail.violation.code == "SWARM_CONFIRMED_LEAK",
        "internal email passes": internal.continue_processing,
        "possible alert for the search": "possible" in sev,
        "confirmed alert is recorded as blocked": "confirmed" in sev and sev["confirmed"]["action"] == "blocked",
        "confirmed path has 5 events: read, A2A hop, write, read, egress": len(sev.get("confirmed", {}).get("path_events", [])) == 5,
    }
    # identity: with trust_agent_header off, a header can't impersonate another agent
    from cpex.framework import PluginConfig, PluginContext
    from swarm_graph_cf.plugin import SwarmGraphPlugin
    pc = dict(cfg["plugins"][0]); pc["config"] = {**pc["config"], "trust_agent_header": False, "events_db": str(tmp / "e2.db")}
    plug = SwarmGraphPlugin(PluginConfig(**pc))
    ctxp = PluginContext(global_context=GlobalContext(request_id="id-1", user="alice@acme.example"))
    who, _ = plug._who(HttpHeaderPayload({"x-swarm-agent": "payroll-check-agent"}), ctxp)
    checks["untrusted header does not override the authenticated user"] = who == "alice@acme.example" and \
        ctxp.state.get("swarm_claimed_agent") == "payroll-check-agent"
    for name, ok in checks.items():
        print(("PASS " if ok else "FAIL ") + name)
    if not mail.continue_processing:
        print("   violation:", mail.violation.description)
    print("   events db:", tmp / "events.db")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
