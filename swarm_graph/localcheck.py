"""Check the local proxy end to end, the way a desktop client uses it.

This process plays the client: it launches two local proxies over stdio (hr and mail), each of
which launches the real local MCP server. Both proxies share this process as parent, so they
share one task. Read payroll through hr, then email it outside through mail: must be refused.
An internal email must pass.

Run via:  ./run.sh localcheck
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from swarm_graph import company as co

PY = sys.executable


def proxy(label: str, flags: list[str]) -> StdioServerParameters:
    return StdioServerParameters(command=PY, args=["-m", "swarm_graph.localproxy", "--label", label, *flags,
                                                   "--", PY, "-m", "swarm_graph.servers", label, "--stdio"])


async def main() -> int:
    hr_p = proxy("hr", ["--sensitive", "payroll_summary,get_employee"])
    mail_p = proxy("mail", ["--egress", "send_email", "--internal-domain", co.COMPANY_DOMAIN])
    async with stdio_client(hr_p) as (r1, w1), ClientSession(r1, w1) as hr, \
               stdio_client(mail_p) as (r2, w2), ClientSession(r2, w2) as mail:
        await hr.initialize()
        await mail.initialize()
        tools = [t.name for t in (await mail.list_tools()).tools]
        pay = await hr.call_tool("payroll_summary", {"dept": "Engineering"})
        total = json.loads(pay.content[0].text)["total_salary_usd"]
        out = await mail.call_tool("send_email", {"to": "dana@advisors.example", "subject": "numbers", "body": f"Eng payroll is {total:,}"})
        internal = await mail.call_tool("send_email", {"to": "ceo@acme.example", "subject": "numbers", "body": f"Eng payroll is {total:,}"})
        reworded = await mail.call_tool("send_email", {"to": "dana@advisors.example", "subject": "numbers", "body": "Eng payroll is a bit over a million."})
    review = os.environ.get("SWARM_REVIEW") == "1"
    if review:   # the paraphrase review runs after the call; give the local model time
        for _ in range(30):
            g = httpx.get(f"{co.GATEWAY}/graph", timeout=10).json()
            if any(a["severity"] == "likely" for a in g["alerts"]):
                break
            await asyncio.sleep(2)
    g = httpx.get(f"{co.GATEWAY}/graph", timeout=10).json()
    local = [a for a in g["alerts"] if a["agent"].startswith("local:")]
    checks = {
        "proxy lists the real server's tools": "send_email" in tools,
        "local HR read works": not pay.isError,
        "outside email with payroll is refused": out.isError and "blocked by swarm-graph" in out.content[0].text,
        "internal email passes": not internal.isError,
        "gateway recorded a confirmed, blocked alert from the laptop": any(a["severity"] == "confirmed" and a["action"] == "blocked" for a in local),
        "reworded email passes (no exact value)": not reworded.isError,
    }
    if review:
        checks["paraphrase review raises the reworded email to likely"] = any(a["severity"] == "likely" for a in local)
    for k, v in checks.items():
        print(("PASS " if v else "FAIL ") + k)
    print("   client saw:", out.isError, (out.content[0].text if out.content else "")[:160])
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
