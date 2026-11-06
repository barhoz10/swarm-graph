# Swarm Graph guardrail for Lasso MCP Gateway

A guardrail plugin for [Lasso's open-source MCP gateway](https://github.com/lasso-security/mcp-gateway) (`pip install mcp-gateway`). Lasso's gateway is a local stdio proxy: a desktop client launches it once, and it proxies every MCP server in its `mcp.json`. That makes the whole gateway process one client session, so a read through one server and an egress through another form one chain.

| Hook | What it does |
| --- | --- |
| `process_request` | An egress tool is graded before it runs. A confirmed leak returns `None`, so Lasso blocks the call |
| `process_response` | A sensitive tool's result taints the session. Shared-doc writes and reads move taint |

## Run

```bash
uv venv --python 3.13 .venv-lasso
uv pip install --python .venv-lasso/bin/python mcp-gateway "mcp>=1.10,<2" -e .
.venv-lasso/bin/python integrations/lasso/check.py
```

Lasso only discovers its built-in plugins, so start the gateway with `integrations/lasso/run_gateway.py` (it registers ours, then runs Lasso's CLI) and `-p swarm-graph`. Configuration goes in the JSON file named by `SWARM_LASSO_CONFIG`, because Lasso passes plugins an empty config. The keys are listed in `swarm_graph_lasso.py`.

## Verified (2026-11-06, mcp-gateway 1.2.1)

`check.py` plays the client. It launches the gateway, which launches the hr, files and mail servers over stdio, and the chain runs HR read, then shared doc, then outside email. **5/5 checks pass:** the outside email with the payroll figure is blocked and never reaches the mail server, the internal email passes, and a confirmed, blocked alert is logged.

## Notes

- **mcp-gateway 1.2.1 needs MCP SDK 1.x.** It imports `mcp.server.fastmcp`, which MCP 2.x removed, so pin `mcp<2`.
- **Upstream bug:** when a call is blocked, mcp-gateway 1.2.1 builds `CallToolResult(outputs=...)`, but the field is `content`. The client therefore gets a pydantic validation error instead of "Gateway policy violation". The block itself holds. This is a one-line fix in `mcp_gateway/gateway.py` and could be reported upstream.
- The built-in `xetrack` tracing plugin logs an import error when `xetrack` isn't installed. It doesn't affect guardrails.
