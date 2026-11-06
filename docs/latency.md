# Gateway latency, end to end

Measured 2026-11-06 11:05 on the local prototype (one laptop, loopback). 300 sequential calls of `tickets.list_open_tickets`, after 10 warm-up calls each.

| Path | p50 (ms) | p95 (ms) |
| --- | --- | --- |
| Direct MCP client, persistent session | 1.48 | 1.75 |
| Through the gateway (HTTP API, policy, taint, log, pooled session) | 2.34 | 2.60 |
| **Added by the gateway** | **0.86** | **0.85** |
| 10 clients in parallel, through the gateway | 12.47 | 16.09 |

Parallel run: 300 calls in 0.5 s (574 calls/s).

The gateway's own `gw_ms` metric (policy, taint and logging only) is lower, because it leaves out the HTTP hop from the agent to the gateway and the gateway's MCP call. This table is the number to quote.
