"""Local proxy: put a developer machine's local MCP servers under the same taint engine.

Most MCP servers run locally, launched by a desktop client (Claude Desktop, Cursor, an IDE)
over stdio, so a central gateway never sees them. This proxy sits between the client and one
local server: the client launches the proxy instead of the server, and the proxy launches the
real server. Every tool call is checked with the central gateway before it runs (/observe/pre)
and reported after (/observe/post). A confirmed leak is refused before it reaches the server.

Proxies started by the same client share one task context (host + client process id), so a
chain across local servers is caught: read from a local HR tool, then send through a local
mail tool.

Example, in a client's MCP config:
  "hr":   {"command": "python", "args": ["-m", "swarm_graph.localproxy", "--label", "hr",
           "--sensitive", "payroll_summary,get_employee", "--", "python", "-m", "swarm_graph.servers", "hr", "--stdio"]}
  "mail": {"command": "python", "args": ["-m", "swarm_graph.localproxy", "--label", "mail",
           "--egress", "send_email", "--internal-domain", "acme.example", "--", "python", "-m", "swarm_graph.servers", "mail", "--stdio"]}

Env: SWARM_GATEWAY (default http://127.0.0.1:8700), SWARM_AGENT (default local:<host>), SWARM_CTX (override task id),
     SWARM_FAIL_OPEN=1 to allow calls when the gateway is unreachable (default: fail closed for egress only).
"""
from __future__ import annotations

import argparse
import asyncio
import os
import socket
import sys

import httpx
import mcp.types as types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server

from swarm_graph import leak

GW = os.environ.get("SWARM_GATEWAY", "http://127.0.0.1:8700")


def parse() -> tuple[argparse.Namespace, list[str]]:
    if "--" not in sys.argv:
        sys.exit("usage: python -m swarm_graph.localproxy [options] -- <command to start the real MCP server>")
    i = sys.argv.index("--")
    ap = argparse.ArgumentParser(prog="swarm_graph.localproxy")
    ap.add_argument("--label", required=True, help="name of this server in the graph, e.g. hr")
    ap.add_argument("--sensitive", default="", help="comma-separated tools whose results are private data")
    ap.add_argument("--egress", default="", help="comma-separated tools that send data outside")
    ap.add_argument("--recipient-arg", default="to")
    ap.add_argument("--internal-domain", default="")
    ap.add_argument("--doc-write", default="", help="tool:arg that writes a shared doc, e.g. write_doc:doc")
    ap.add_argument("--doc-read", default="", help="tool:arg that reads a shared doc")
    return ap.parse_args(sys.argv[1:i]), sys.argv[i + 1:]


def _text(content) -> str:
    return "\n".join(getattr(c, "text", "") for c in content or [])


async def main() -> None:
    opts, cmd = parse()
    sensitive = {t for t in opts.sensitive.split(",") if t}
    egress = {t for t in opts.egress.split(",") if t}
    dw = opts.doc_write.split(":") if opts.doc_write else None
    dr = opts.doc_read.split(":") if opts.doc_read else None
    host = socket.gethostname().split(".")[0]
    agent = os.environ.get("SWARM_AGENT", f"local:{host}")
    ctx = os.environ.get("SWARM_CTX", f"{host}:{os.getppid()}")   # every proxy of one client shares this
    fail_open = os.environ.get("SWARM_FAIL_OPEN") == "1"

    params = StdioServerParameters(command=cmd[0], args=cmd[1:], env={**os.environ})
    async with stdio_client(params) as (r, w), ClientSession(r, w) as upstream, httpx.AsyncClient(timeout=10) as gw:
        await upstream.initialize()
        server = Server(f"swarm-proxy:{opts.label}")

        @server.list_tools()
        async def list_tools() -> list[types.Tool]:
            # Re-advertise without outputSchema: the proxy returns the upstream content blocks,
            # and a declared schema would make the SDK demand structured output as well.
            return [t.model_copy(update={"outputSchema": None}) for t in (await upstream.list_tools()).tools]

        @server.call_tool()
        async def call_tool(name: str, arguments: dict) -> list[types.Content]:
            args = arguments or {}
            externals = leak.external_recipients(args, opts.internal_domain, (opts.recipient_arg, "cc", "bcc"))
            has_recipients = any(k in args for k in (opts.recipient_arg, "cc", "bcc"))
            is_egress = name in egress and (bool(externals) or not has_recipients)
            meta = {"agent": agent, "ctx": ctx, "server": opts.label, "tool": name, "args": args,
                    "sensitive": name in sensitive, "label": opts.label, "egress": is_egress,
                    "recipient": leak.single_recipient(externals),
                    "doc_write": str(args.get(dw[1])) if dw and name == dw[0] else None,
                    "doc_read": str(args.get(dr[1])) if dr and name == dr[0] else None}
            try:
                pre = (await gw.post(f"{GW}/observe/pre", json=meta)).json()
            except Exception as exc:  # noqa: BLE001
                if is_egress and not fail_open:
                    raise RuntimeError(f"swarm-graph gateway unreachable, egress refused: {exc}") from exc
                pre = {"allow": True, "call_id": None}
            if not pre.get("allow"):
                raise RuntimeError(f"blocked by swarm-graph: {pre.get('reason')}")
            res = await upstream.call_tool(name, args)
            if pre.get("call_id"):
                try:
                    await gw.post(f"{GW}/observe/post", json={"call_id": pre["call_id"], "ok": not res.isError, "result": _text(res.content)})
                except Exception:  # noqa: BLE001
                    pass
            if res.isError:
                raise RuntimeError(_text(res.content) or "tool error")
            return list(res.content)

        async with stdio_server() as (cr, cw):
            await server.run(cr, cw, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
