# swarm-graph

A working prototype of **network security for agent swarms**: real LLM agents, real MCP servers, and a gateway that sees every interaction, tracks where sensitive data goes, and alerts when it reaches a way out of the company.

Everything runs locally on `127.0.0.1`. All company data is fake. Egress tools (web, external mail, payments) never touch the internet: they record what an agent tried to send.

## What runs

| Part | What it is |
| --- | --- |
| `swarm_graph/company.py` | The simulated company: 32 agents in 5 departments plus a shared layer, 8 MCP servers, fake customers, employees, tickets and invoices |
| `swarm_graph/servers.py` | 8 real MCP servers (streamable HTTP, MCP SDK 1.x): tickets, crm, finance, hr, code, files, web, mail |
| `swarm_graph/gateway.py` | The gateway on port 8700. Every tool call and agent-to-agent message passes here. Logs events to `data/events.db`, tracks taint per task, raises chain alerts, enforces policy and runtime edge cuts |
| `swarm_graph/agents.py` | All 32 agents as real LLM agents on Ollama (`qwen3:14b` by default, native tool calling) |
| `swarm_graph/driver.py` | Sends the company ordinary work, as employees would |
| `swarm_graph/leak.py` | Fingerprints of private values, so an alert is graded confirmed / owner / possible |
| `swarm_graph/graph.py` | Graph engine over live events: hubs, Louvain clusters, containability, minimum-cut containment, gateway latency |
| `swarm_graph/ui.html` | Live dashboard at http://127.0.0.1:8700/ui |
| `swarm_graph/report.py` | The same analysis in the terminal |

## How detection works

1. A tool marked *sensitive* (for example `crm.get_customer`) returns data: the task context that called it gets a label such as `crm`, with the event that caused it.
2. When that agent messages another agent, the label and its path travel with the message. The receiving agent's task starts with the same label.
3. When any context holding a label calls an *egress* tool (web search, external email, payment), the gateway logs a **chain alert** with the full path: sensitive read, then each hop, then the egress.

4. Shared documents carry taint too: a tainted task that writes a doc taints it, and whoever reads it later inherits the labels.
5. Each alert is graded by what is actually in the outgoing payload. Sensitive results leave fingerprints (names, emails, card digits, money amounts, including rewritten forms such as `$1.84M`):
   - **confirmed**: private values are in the payload
   - **owner**: the only values found belong to the recipient (a customer emailed their own account)
   - **possible**: the task touched private data, but none of it is in the payload
6. With `GATEWAY_MODE=enforce`, a confirmed leak is blocked before it leaves. Only that call is refused. The agent and its edges keep working.

No single step is blocked or even suspicious on its own. The alert comes from the combination, across agents.

## What the graph engine adds

- **Hubs**: betweenness centrality on observed traffic
- **Clusters**: Louvain communities, compared with the org chart through a containability score, 100 × (1 − average conductance)
- **Outsiders**: agents that actually work inside another department's cluster
- **Surgical containment**: a minimum cut from private-data sources to ways out, over the chains seen so far. Cost is the normal traffic the cut would stop, compared with isolating the agents involved
- **Latency**: gateway overhead per call, apart from the backend MCP call

## Run it

Requires Ollama with a tool-calling model (`ollama pull qwen3:14b`) and [uv](https://docs.astral.sh/uv/).

```bash
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python -r requirements.txt
./run.sh up                       # servers, gateway, agents (GATEWAY_MODE=enforce ./run.sh up to block)
open http://127.0.0.1:8700/ui     # live dashboard
./run.sh drive --every 5 --count 30
./run.sh report
./run.sh down
```

Cut an edge at runtime (containment), for example stop report-agent from reaching the web:

```bash
curl -s -X POST http://127.0.0.1:8700/cut -H 'content-type: application/json' -d '{"source":"report-agent","target":"web"}'
```

## Next

- Apply the suggested cut automatically and measure the work it stops
- Scale: more agents and a traffic generator built from real agent behaviour
