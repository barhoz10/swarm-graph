# Pilot guide: two weeks, monitor mode first

For a design partner that runs AI agents through an MCP gateway. The goal: find out whether private data crosses between your agents toward a way out, without blocking anything until you decide to.

## What you install (about 15 minutes)

| You run | Install | Notes |
| --- | --- | --- |
| IBM ContextForge | The `swarm_graph_cf` plugin: `code/integrations/contextforge/` | `mode: audit` = alerts only. Header passthrough for `X-Swarm-Agent` and `X-Swarm-Ctx`, globally and per gateway |
| Lasso MCP Gateway | The `swarm-graph` guardrail: `code/integrations/lasso/` | `"enforce": false` in the JSON config = alerts only |
| Local MCP servers on laptops | `code/swarm_graph/localproxy.py` around each server; `code/swarm_graph/discover.py` lists the servers that aren't covered | `GATEWAY_MODE=monitor` on the collector |

Then classify your tools. `python -m swarm_graph.classify` suggests which tools return private data and which send data out. You confirm the list; a missed tool is a blind spot.

Then set the policy with your security team. Defaults are provided, and you only confirm them:

- **Sensitive data:** taken from your DLP classifier and labels where available.
- **Trusted and untrusted sources:** inbound mail, web pages, outside agents and unknown skills start as untrusted.
- **Impact of each action:** high (payments, permission changes, deletion, production config, sending out) down to none (reads).
- **Boundaries per workflow:** for example, a payment budget, or settings that must not be weakened.

## What we collect, and what we don't

- **Events stay on your side.** They go to a SQLite file on the gateway host. Nothing leaves your network, and there is no phone-home.
- **Turn on redaction** (`redact: true` / `SWARM_REDACT=1`). Logged arguments and messages then hold `[hr.total_salary_usd]` instead of the value. The fingerprints used for matching live in memory only.
- **The paraphrase check runs on a local model** (Ollama). No payload goes to an outside API.

## The two weeks

| When | What happens | Who |
| --- | --- | --- |
| Day 1 | Install in monitor mode, confirm the tool classes, check latency | Your platform engineer and us |
| Days 2–7 | Normal work, no changes | Nobody |
| Day 8 | First findings report (`python -m swarm_graph.pilot_report events.db --org "<you>"`). Review each chain: expected flow or real exposure? | Your security lead and us, 45 minutes |
| Days 9–13 | Mark expected flows as allowed. Optionally switch confirmed leaks to enforce for one agent group | Your call |
| Day 14 | Final report and a go / no-go on continuing | Both |

## What success looks like (agreed before we start)

1. At least one real multi-hop chain found that your current tools didn't flag. Or a clear answer that you have none, which is also worth knowing.
2. No latency your agents notice: target p95 under 5 ms added per call. The prototype adds 0.85 ms at p95 end to end (`./run.sh bench`).
3. Containment you would actually use: a suggested cut that stops the chain at a fraction of the cost of turning agents off.

An example report from a simulated run is in [pilot-report-example.md](pilot-report-example.md).
