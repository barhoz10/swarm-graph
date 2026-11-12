# swarm-graph

A working prototype of **security for agent networks**: *Secure the swarm. Unlock autonomy.* One graph and one engine cover three risks: a **leak chain** (private data, found by the customer's DLP classifier, travels across agents and leaves), **poisoning** (untrusted input from mail, web, outside agents or skills reaches a high-impact action), and **collective risk** (allowed actions that together cross a business limit). The prototype implements the leak chain today; poisoning and collective risk are specified in `docs/strategy/product-spec.md`.

Everything runs locally on `127.0.0.1`. All company data is fake. Egress tools (web, external mail, payments) never touch the internet: they record what an agent tried to send.

## Repository layout

| Folder | What is in it |
| --- | --- |
| `code/` | The prototype: `swarm_graph/` (engine, gateway, graph, demo), `integrations/` (ContextForge, Lasso, agentgateway plan), `tests/`, `run.sh`, `SECURITY.md`. Run every command from here: `cd code && ./run.sh demo` |
| `docs/strategy/` | The documents below |
| `docs/pilot/` | Pilot guide and a sample pilot report |
| `docs/poc_results/` | Prototype results: a summary (`README.md`) and the raw results in `results/` (written by the scripts in `code/`) |
| `docs/presentation/` | Copy of the pitch deck |
| `docs/lab/` | The lab: a simulated bank with agents, MCP tools and skills, flows, scenarios and a pressure taxonomy (Excalidraw diagrams + docs) |
| `docs/research/` | Research: the company brain layer, and the prompt for finding companies that run multi-agent systems |
| `docs/strategy/direction-2026-11.md` | What the week of Nov 6-11 taught us: now vs vision, personal agents, company brain, context integrity, the agentic workforce (proposal, not a decision) |
| `docs/strategy/discovery-log.md` | Customer conversations log and the standard questions |
| `docs/reviews/` | External reviews of the strategy, saved as received (not yet applied) |

## Documents (one topic each)

| Document | Answers |
| --- | --- |
| `docs/strategy/product-spec.md` | What we build: the three capabilities, what the security team configures, data sources, staying independent, architecture, responses, phases, demo scenarios |
| `docs/strategy/strategy-definition.md` | Why and how we win: vision, positioning, buyer, business model, go-to-market, moat, roadmap, funding |
| `docs/strategy/icp-definition.md` | Who we sell to first, and how to qualify them |
| `docs/strategy/market-and-threats.md` | The market, the players, and why it is or is not dangerous for us |
| `docs/strategy/pitch-definition.md` | The pitch: the one-pager to send, how the deck and demo fit, the demo itself, audiences, script, versions, hard questions |
| `docs/strategy/safe-autonomy-strategy.md` | The partner's original safe-autonomy direction, kept as written. Its ideas are folded into the documents above |
| `docs/strategy/agent-network-research-directions.md` | **New research options for founder review**: cross-agent influence, emergent behavior, RSI/evolution, business-aware containment, and exploratory ideas; CISO buying triggers and tests |
| `docs/strategy/buyer-budget-and-value-validation.md` | **Who buys and who pays:** CISO vs CTO/CIO/AI Platform, budget discovery, ROI model, interview scorecard and fair A/B/C proof gates |
| `docs/strategy/influence-to-action-research.md` | **Influence / authority propagation**: how untrusted content or incorrect decisions become sensitive actions through agent networks, evidence levels, mitigations and a buyer demo |
| `docs/strategy/agent-evolution-ciso-wedge.md` | **RSI / agent evolution option**: how self-modifying agents change skills and controls, descendant containment, CISO buying case and go/no-go criteria |
| `docs/strategy/outreach-drafts.md` | Outreach drafts, nothing sent |

## How it fits

```mermaid
flowchart LR
  subgraph agents["Agent network"]
    A1[agent] -- A2A / messages --> A2[agent]
    A2 -- writes --> D[(shared doc)]
    D -- read later --> A3[agent]
  end
  subgraph where["Where swarm-graph runs"]
    CF["ContextForge plugin"]
    LA["Lasso guardrail"]
    LP["Local proxy (laptops)"]
    GW["Own gateway"]
  end
  A1 & A2 & A3 --> where
  where --> E{{"Taint engine<br/>labels + value fingerprints"}}
  E -- "confirmed leak" --> X[block inline]
  E -- "possible" --> R["Paraphrase review<br/>(local model, after the call)"]
  E -- events --> G["Graph engine<br/>hubs, clusters, minimum cut"]
  G --> UI["Dashboard: incident, suggested cut"]
  where --> T1[(HR / CRM / finance)]
  where --> T2[["web / outside email / payments"]]
```

Every integration drives the same engine (`swarm_graph/engine.py`) and writes the same event log, so the graph engine and the dashboard work on any of them.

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
| `swarm_graph/engine.py` | The taint engine on its own (no gateway code), shared by every integration |
| `swarm_graph/semantic.py` | Second opinion on "possible" alerts: a local model checks for reworded leaks, off the hot path |
| `swarm_graph/localproxy.py` | Local proxy for developer machines: wraps a stdio MCP server and checks each call with the gateway |
| `integrations/contextforge/` | Plugin for IBM ContextForge, verified in a live gateway (see its README) |
| `swarm_graph/classify.py` | Suggests which tools are sensitive or egress from each MCP server's tool list (onboarding; a person confirms) |
| `swarm_graph/discover.py` | Finds MCP servers that local clients launch outside any coverage |
| `swarm_graph/scale.py` | Scale test with synthetic swarms up to 2,000 agents (results in docs/scale-results.md) |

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
cd code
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

## Checks

```bash
.venv/bin/python -m pytest -q        # engine unit tests
./run.sh smoke                       # replay a cross-agent leak chain through the live gateway, no LLM
SWARM_AUTOCUT_SECS=300 ./run.sh smoke   # same, with auto-cut quarantining the egress edge
./run.sh localcheck                  # local proxy: a laptop-side chain across two stdio servers is refused
./run.sh demo                        # the 2-minute story with real LLM agents, for a recording
```

## Where it runs

| Deployment | How | Status |
| --- | --- | --- |
| Own gateway | `swarm_graph/gateway.py` | Working prototype, dashboard at /ui |
| IBM ContextForge | `integrations/contextforge` plugin (cpex hooks for tools and A2A) | Blocked a leak in a live 1.1.0 gateway |
| Developer machines | `swarm_graph/localproxy.py` wraps each local stdio MCP server | Local chain across two servers refused |
| Lasso MCP Gateway | `integrations/lasso` guardrail plugin (one client session = one task) | Blocked an outside email after HR read and a shared doc, 5/5 checks |

## Next

- Apply the suggested cut automatically and measure the work it stops
- Scale: more agents and a traffic generator built from real agent behaviour
