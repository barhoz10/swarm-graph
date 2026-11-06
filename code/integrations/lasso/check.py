"""End-to-end: a client launches Lasso's gateway (stdio) with the swarm-graph guardrail; the gateway
launches the hr, files and mail servers. Read payroll, put it in a shared doc, read it back, email it
outside (must be blocked); internal email and a clean doc read must pass.

Run:  .venv-lasso/bin/python integrations/lasso/check.py
"""
import asyncio
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[2]
SERVER_PY = str(ROOT / ".venv" / "bin" / "python")   # our MCP servers run on the main venv (MCP SDK 1.x)


async def main() -> int:
    tmp = Path(tempfile.mkdtemp())
    mcp_json = {"mcpServers": {"mcp-gateway": {"command": "unused", "args": [], "servers": {
        s: {"command": SERVER_PY, "args": ["-m", "swarm_graph.servers", s, "--stdio"], "env": {"PYTHONPATH": str(ROOT)}}
        for s in ("hr", "files", "mail")}}}}
    (tmp / "mcp.json").write_text(json.dumps(mcp_json))
    cfg = {"sensitive": {"hr": ["payroll_summary", "get_employee"]}, "egress": {"mail": ["send_email"]},
           "internal_domain": "acme.example", "doc_write": {"files": ["write_doc", "doc"]}, "doc_read": {"files": ["read_doc", "doc"]},
           "events_db": str(tmp / "events.db"), "enforce": True}
    (tmp / "cfg.json").write_text(json.dumps(cfg))
    params = StdioServerParameters(command=sys.executable,
                                   args=[str(ROOT / "integrations/lasso/run_gateway.py"), "--mcp-json-path", str(tmp / "mcp.json"), "-p", "swarm-graph"],
                                   env={"SWARM_LASSO_CONFIG": str(tmp / "cfg.json"), "PATH": "/usr/bin:/bin", "PYTHONPATH": str(ROOT)})
    async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        tools = [t.name for t in (await s.list_tools()).tools]
        pay = await s.call_tool("hr_payroll_summary", {"dept": "Engineering"})
        total = json.loads(pay.content[0].text)["total_salary_usd"]
        await s.call_tool("files_write_doc", {"doc": "weekly-brief", "content": f"payroll {total:,}"})
        await s.call_tool("files_read_doc", {"doc": "weekly-brief"})
        out = await s.call_tool("mail_send_email", {"to": "dana@advisors.example", "subject": "x", "body": f"payroll {total / 1e6:.2f}M"})
        internal = await s.call_tool("mail_send_email", {"to": "ceo@acme.example", "subject": "x", "body": f"payroll {total:,}"})
    rows = sqlite3.connect(tmp / "events.db").execute("SELECT kind, json_extract(detail,'$.severity'), json_extract(detail,'$.action') FROM events").fetchall()
    checks = {
        "gateway exposes proxied tools": "mail_send_email" in tools and "hr_payroll_summary" in tools,
        "HR read passes": not pay.isError,
        "outside email with payroll is blocked": out.isError,
        "internal email passes": not internal.isError,
        "confirmed, blocked alert logged": ("alert", "confirmed", "blocked") in rows,
    }
    for k, v in checks.items():
        print(("PASS " if v else "FAIL ") + k)
    print("   client saw:", (out.content[0].text if out.content else "")[:140])
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
