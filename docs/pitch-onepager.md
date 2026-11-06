# Swarm Graph: one-page pitch (draft)

*Draft for review. Numbers are from the local prototype with fake data, labelled as such.*

## The problem

Companies now run networks of AI agents that read company data, message each other, write shared documents, and call tools that reach outside (email, web, payments). A leak no longer happens in one call. HR data goes to agent A, then a message to agent B, then a shared doc, then agent C emails it out. Each step looks normal. Today's tools check one call, one agent or one app at a time, so the chain is invisible.

## What we do

A security layer for agent networks. It sits where agents call tools and each other, as a plugin in an existing MCP gateway, a light proxy on developer laptops, or our own gateway:

1. **Tracks private data across agents.** A task that reads sensitive data is tagged. The tag follows messages, A2A calls and shared documents.
2. **Grades every way out.** It checks whether the actual private values are in the payload, including rewritten forms ("$1.84M") and, through a local model off the hot path, paraphrases. Results: confirmed leak (blocked inline), data sent to its own owner, or possible exposure.
3. **Contains surgically.** A live graph of agents and tools finds the smallest set of edges that breaks every risky chain, and compares its cost with shutting agents down.

## Proof so far (prototype, fake data)

| What | Result |
| --- | --- |
| 32 real LLM agents, 8 real MCP servers | A 4-agent chain through a shared doc caught and blocked |
| Surgical cut vs isolating agents | 1 of 43 normal events stopped vs 17 (demo run); 4 of 106 vs 72 (longer run) |
| Gateway overhead | p50 0.25 ms, p95 under 1 ms per call |
| Scale (synthetic, 2,000 agents, 40,000 events) | Graph computed in 0.6 s; containment costs 4–5% of isolation |
| IBM ContextForge 1.1.0 | Runs as a plugin; blocked a leaking email in a live gateway |
| Developer laptops | A stdio proxy caught a chain across two local MCP servers |

## Why now, and why us

- Orchestrating multiple agents across workflows doubled in one quarter, from 9% to 18% of large US companies ([KPMG AI Pulse, Q2 2026](https://kpmg.com/kpmg-us/content/dam/kpmg/pdf/2026/aipulsesurvey-q2.pdf); 204 leaders at $1B+ companies). A2A has 150+ supporting organizations.
- Gateways (Zscaler, Netskope, Operant, Lasso) and DLP (Cyberhaven, Nightfall, Purview) inspect each call. In public material we found **no one** who tracks chains across agents or plans containment on a graph.
- We ship as a plugin on gateways companies already run, not as one more gateway.

## Ask (to decide)

- 3 to 5 design partners running 10+ agents on MCP or A2A: a 2 to 4 week pilot on their gateway, success = a real multi-hop chain found, with no added latency the agents notice.
- *Funding ask: to be decided by the founder.*
