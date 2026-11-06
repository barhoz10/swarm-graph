# Swarm Graph plugin for IBM ContextForge

Puts the swarm-graph taint engine inside [ContextForge](https://ibm.github.io/mcp-context-forge/), so a gateway that is already deployed gets cross-agent chain detection. Agents and tools don't change.

| Hook | What it does |
| --- | --- |
| `tool_post_invoke` | A sensitive tool's result taints the task (labels plus fingerprints of the private values). A shared-doc write taints the doc, and a later read inherits it |
| `tool_pre_invoke` | An egress tool is graded before it runs: confirmed, owner or possible. A confirmed leak is blocked with violation `SWARM_CONFIRMED_LEAK` |
| `agent_pre_invoke` | An A2A call: the callee's task inherits the caller's taint. The plugin stamps `x-swarm-agent` and `x-swarm-ctx` into the forwarded headers |

Events go to SQLite in the swarm-graph schema (`events_db`), so the graph engine and report read them unchanged.

## Try it

```bash
uv venv --python 3.13 .venv-cf
uv pip install --python .venv-cf/bin/python mcp-contextforge-gateway -e .
.venv-cf/bin/python -W ignore integrations/contextforge/test_plugin.py
```

The test runs the plugin through ContextForge's own `PluginManager` (the same path the gateway uses) and replays the chain: HR read, A2A hop, shared doc, outside email. Result: 7 of 7 checks pass, and the email is blocked.

## Verified in a live ContextForge gateway

Run on 2026-11-06 against mcp-contextforge-gateway 1.1.0 on 127.0.0.1:4444, with five swarm-graph MCP servers registered (hr, files, web, mail, finance). `live_check.sh` sends JSON-RPC `tools/call` requests through the gateway:

| Step | Call | Result |
| --- | --- | --- |
| 1 | payroll-check-agent: `hr-payroll-summary` | Passes. The task is tainted `hr` |
| 2 | payroll-check-agent: `files-write-doc` weekly-brief | Passes. The doc is tainted |
| 3 | meeting-notes-agent, a different task: `files-read-doc` weekly-brief | Passes. The task inherits `hr` through the doc |
| 4 | meeting-notes-agent: `mail-send-email` to dana@advisors.example, "Payroll is 1.05M" | **Blocked**: JSON-RPC error `Plugin Violation: This call would send private company data outside (total_salary_usd)`. The mail server never received it |
| 5 | Same task: email to ceo@acme.example | Passes (internal) |
| 6 | Same task: `web-web-search` "market salary trends" | Passes, alert `possible` |

The graph engine reads the plugin's events: two alerts, both "across agents, through a shared document", and a suggested cut of `doc:weekly-brief -> meeting-notes-agent`.

Local run settings (all on 127.0.0.1): `AUTH_REQUIRED=false`, `SSRF_ALLOW_LOCALHOST=true`, `PLUGINS_ENABLED=true`, `PLUGINS_CONFIG_FILE=integrations/contextforge/config.yaml`, header passthrough as below, and secrets from `python -m mcpgateway.scripts.init_secrets`. RBAC still needs an admin token (`python -m mcpgateway.utils.create_jwt_token`).

To load it in a running gateway: `PLUGINS_ENABLED=true PLUGINS_CONFIG_FILE=integrations/contextforge/config.yaml`. Set `sensitive_tools` and `egress_tools` to your ContextForge tool names.

## Notes and limits

- Tested with mcp-contextforge-gateway 1.1.0 and cpex 0.1.4. In cpex, `mode: sequential` can block and `audit` only observes. Older docs call these `enforce` and `permissive`.
- **Task context.** Taint follows a task by `x-swarm-ctx`. The plugin sets it on every A2A hop it sees. Agents calling tools must forward it, the way they forward tracing headers. Without it, each request is its own task, so chains inside one agent are still caught but hops are not. The production path is W3C `baggage`, which ContextForge already propagates.
- `ToolPreInvokePayload.headers` is deprecated in cpex 0.1.4 in favour of `extensions.http.headers`. The plugin reads the old field for now.
- **State is shared per process, not per plugin instance.** ContextForge builds a plugin manager per request context, so an instance's own fields don't outlive one request. State is in memory per gateway process. Several workers or replicas would need a shared store (for example Redis).
- **Headers need passthrough.** Plugins only see headers that ContextForge passes through. Set `ENABLE_HEADER_PASSTHROUGH=true` and allow `X-Swarm-Agent` and `X-Swarm-Ctx`. A registered server's own `passthrough_headers` overrides the global list, so set it per gateway too (`PUT /gateways/{id}`).
