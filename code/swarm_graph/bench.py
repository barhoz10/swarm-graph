"""End-to-end latency: what the gateway really adds to a tool call.

Compares, for the same tool call:
  direct     an MCP client with one persistent session, straight to the server (the baseline)
  gateway    the same call through the gateway's HTTP API, as agents make it (HTTP hop, policy,
             taint, logging, pooled MCP session to the server)
The added latency is gateway minus direct, end to end. Also: 10 calls in parallel.

Run via:  ./run.sh bench        (starts servers and gateway without agents)
Writes docs/latency.md.
"""
from __future__ import annotations

import asyncio
import statistics
import time
from pathlib import Path

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from swarm_graph import company as co

OUT = Path(__file__).resolve().parents[2] / "docs" / "poc_results" / "results" / "latency.md"
N = 300


def pct(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


async def direct(n: int) -> list[float]:
    url = f"http://127.0.0.1:{co.SERVERS['tickets']['port']}/mcp"
    out = []
    async with streamablehttp_client(url) as (r, w, _), ClientSession(r, w) as s:
        await s.initialize()
        for _ in range(10):
            await s.call_tool("list_open_tickets", {})
        for _ in range(n):
            t = time.perf_counter()
            await s.call_tool("list_open_tickets", {})
            out.append((time.perf_counter() - t) * 1000)
    return out


async def via_gateway(n: int, client: httpx.AsyncClient, ctx: str = "bench") -> list[float]:
    body = {"agent": "triage-agent", "ctx": ctx, "server": "tickets", "tool": "list_open_tickets", "args": {}}
    for _ in range(10):
        await client.post(f"{co.GATEWAY}/call", json=body)
    out = []
    for _ in range(n):
        t = time.perf_counter()
        r = await client.post(f"{co.GATEWAY}/call", json=body)
        r.raise_for_status()
        out.append((time.perf_counter() - t) * 1000)
    return out


async def main() -> None:
    d = await direct(N)
    async with httpx.AsyncClient(timeout=30) as client:
        g = await via_gateway(N, client)
        t = time.perf_counter()
        par = await asyncio.gather(*(via_gateway(30, client, f"bench-{i}") for i in range(10)))
        par_secs = time.perf_counter() - t
    flat = [x for xs in par for x in xs]
    added50, added95 = statistics.median(g) - statistics.median(d), pct(g, 0.95) - pct(d, 0.95)
    lines = ["# Gateway latency, end to end", "",
             f"Measured {time.strftime('%Y-%m-%d %H:%M')} on the local prototype (one laptop, loopback). "
             f"{N} sequential calls of `tickets.list_open_tickets`, after 10 warm-up calls each.", "",
             "| Path | p50 (ms) | p95 (ms) |", "| --- | --- | --- |",
             f"| Direct MCP client, persistent session | {statistics.median(d):.2f} | {pct(d, 0.95):.2f} |",
             f"| Through the gateway (HTTP API, policy, taint, log, pooled session) | {statistics.median(g):.2f} | {pct(g, 0.95):.2f} |",
             f"| **Added by the gateway** | **{added50:.2f}** | **{added95:.2f}** |",
             f"| 10 clients in parallel, through the gateway | {statistics.median(flat):.2f} | {pct(flat, 0.95):.2f} |", "",
             f"Parallel run: {len(flat)} calls in {par_secs:.1f} s ({len(flat) / par_secs:.0f} calls/s).", "",
             "The gateway's own `gw_ms` metric (policy, taint and logging only) is lower, because it leaves out the HTTP hop "
             "from the agent to the gateway and the gateway's MCP call. This table is the number to quote."]
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    asyncio.run(main())
