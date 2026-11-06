# Proof of concept: summary of results

Everything here comes from a local prototype on one laptop: a simulated company with fake data, real LLM agents (qwen3:14b) and real MCP servers. These numbers test the design. They are not customer results. Only the **leak chain** capability is built and measured; poisoning and collective risk are designed on the same engine but not built yet.

The raw results are in [`results/`](results/). The scripts in `code/` write them.

## Headline

| What | Result | Source |
| --- | --- | --- |
| Real leaks blocked across agents (80 ordinary tasks, no attacks) | 6 of 6 blocks were real leaks (first run, before two fixes: 6 of 10) | [llm-run](results/llm-run-2026-11-06.md) |
| Surgical cut vs isolating agents | 9 normal events stopped vs 183 (20 times less disruption) | [llm-run](results/llm-run-2026-11-06.md) |
| Labelled leak set, both detection layers | 19 of 19 leaks caught, 0 false alarms (30 cases) | [eval](results/eval-results.md) |
| Latency added by the gateway, end to end | +0.86 ms median, +0.85 ms p95 per call | [latency](results/latency.md) |
| Graph at 2,000 agents (synthetic) | Computed in 0.6 s; the cut costs 4 to 5% of isolation | [scale](results/scale-results.md) |

## 1. LLM run: 32 agents, 80 tasks ([details](results/llm-run-2026-11-06.md))

- Two runs of 80 ordinary tasks, 32 agents, 8 MCP servers, enforce mode.
- **First run:** 10 blocks, of which 6 were real leaks. Company numbers and a customer record went into a shared document, and a different agent then emailed them to an outside advisor. The 4 wrong blocks had two causes: a substring bug (a short name matched inside a longer one) and a missing policy (company names in a web search). Both were fixed and tests were added.
- **Second run, with the fixes:** 6 of 6 blocks were real leaks. There were no wrong blocks, and owner emails were let through.
- **Containment:** cutting 3 to 4 edges stopped 9 to 15 normal events. Isolating the agents involved would have stopped 183 to 195.
- **Paraphrase review:** 6 of 6 "possible" alerts were judged right, at 6 to 14 s each, after the call and never delaying it.
- **Stable finding:** the same four agents came out working outside their department in both runs (support agents inside the sales cluster, through the CRM).

## 2. Detection quality ([details](results/eval-results.md))

| Layer | Precision | Recall |
| --- | --- | --- |
| Value matching (inline) | 1.00 | 0.68 |
| Local model, paraphrases (after the call) | 1.00 | 0.89 |
| Both together | 1.00 | 1.00 (19 of 19) |

- Value matching catches exact, rounded and encoded values (base64, hex, URL encoding, values split across calls) in about 0.1 ms per call.
- It misses paraphrases ("a bit over a million"). The model layer exists to catch those.
- The file in `results/` currently holds only the value-matching layer, because the last run of the script did not include the model.
- The set is small (30 cases) and we wrote it ourselves.

## 3. Latency ([details](results/latency.md))

- 300 sequential calls: direct MCP client 1.48 ms vs through the gateway 2.34 ms. The gateway adds **0.86 ms** (p50).
- With 10 parallel clients the single-process prototype reaches 12.5 ms median.

## 4. Scale ([details](results/scale-results.md))

- Synthetic traffic, 50 to 2,000 agents, 3 seeds each. The graph takes 0.6 s at 2,000 agents.
- The minimum cut costs 4 to 5% of isolation at every size.
- The containability metric is stable at scale. The clusters beat the org chart in every run, but only by about one point. That is expected, because the synthetic traffic is built from departments; real traffic is needed to show hidden structure.

## 5. Integrations

- **IBM ContextForge:** the plugin on the tool and A2A hooks blocked the leak inside a live gateway.
- **Lasso MCP Gateway:** the guardrail plugin blocked the same chain and passed 5 of 5 checks.
- **Developer laptops:** a local proxy for stdio MCP servers, plus a scan for uncovered servers.

## What these results do not show

- Real traffic and real precision. That needs design partners.
- Poisoning and collective risk, which are not built yet.
- Agents that skip every gateway, heavy encodings (encryption, compression), and multi-replica production scale.
