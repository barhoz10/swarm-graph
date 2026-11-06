# agentgateway (Solo.io) integration: plan, not built yet

**The answer:** yes. agentgateway calls an external policy server for MCP traffic through **ExtMCP**, an ext_authz-style gRPC service that receives MCP-native payloads. It maps one to one onto the engine's calls.

Source: [MCP guardrails overview](https://agentgateway.dev/docs/standalone/latest/documentation/mcp/guardrails/about/) and [remote guardrail setup](https://agentgateway.dev/docs/standalone/latest/documentation/mcp/guardrails/setup/), read 2026-11-06.

| agentgateway | swarm-graph engine |
| --- | --- |
| `ExtMcp.CheckRequest` (request phase, before the backend) | `before_egress` for egress tools; a deny returns `AuthorizationError` and the client sees a tool error |
| `ExtMcp.CheckResponse` (response phase, carries `result`) | `after_tool`: taint from sensitive results, shared-doc writes and reads |
| `failureMode: failClosed` / `failOpen` | Same choice as the local proxy (fail closed for egress) |
| `methods: {tools/call: full}` | Both phases on tool calls |
| Session: the `mcp-session-id` header | Task context (to confirm in `ext_mcp.proto`) |

Config sketch, standalone:

```yaml
routes:
- policies:
    mcpGuardrails:
      processors:
      - kind: remote
        host: "localhost:9001"        # swarm-graph ExtMCP server
        failureMode: failClosed
        methods:
          tools/call: full
```

## To build it (about half a day)

1. Get `ext_mcp.proto` from the agentgateway repo. Generate Python stubs with `grpcio-tools`.
2. `integrations/agentgateway/extmcp_server.py`: a gRPC server on h2c, port 9001, driving `swarm_graph.engine` as the ContextForge plugin does.
3. Test end to end: the agentgateway binary in front of our stdio servers, then the same chain as `live_check.sh`.

**Needs your OK:** step 3 downloads and runs the agentgateway release binary from GitHub. I didn't do that overnight.

## Why it matters

Three gateway hosts (ContextForge in Python, Lasso as a local proxy, agentgateway in Rust under the Linux Foundation) cover the main open-source gateways. That supports the position "the analysis and containment layer for whatever gateway you run".
