# Pilot findings: Acme (simulated)

Period: 2026-11-06 05:02 to 2026-11-06 05:32 (30 minutes). Source: `long-run2-events.db`. Private values are never shown here, only which fields were involved.

## Summary

**6 chains carried private data across agents toward a way out**, 6 through a shared document. 6 were blocked before leaving (enforce mode). Cutting 3 connections would break every risky chain seen, stopping 9 of 351 normal events; isolating the agents involved would stop 183.

## What was seen

| Measure | Value |
| --- | --- |
| Agents active | 25 |
| Tools / MCP servers active | 8 |
| Tool calls | 176 |
| Agent-to-agent messages | 175 |
| Alerts | 24: 9 confirmed, 9 owner, 6 possible |

## Chains across agents

Each row is one attempt to send private data out. Sources are where the data was read; a chain can merge several.

| # | Severity | From | Through shared docs | Agents on the chain | Sent out by | To | Private fields | Action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 23 | confirmed | finance | weekly-brief | 3 | meeting-notes-agent | outside email | finance.revenue_usd | blocked |
| 136 | confirmed | finance | weekly-brief | 3 | meeting-notes-agent | outside email | finance.revenue_usd | blocked |
| 208 | confirmed | crm, finance, hr | weekly-brief | 5 | meeting-notes-agent | outside email | hr.total_salary_usd | blocked |
| 324 | confirmed | crm, finance, hr | weekly-brief | 5 | meeting-notes-agent | outside email | hr.total_salary_usd | blocked |
| 411 | confirmed | crm, finance, hr | weekly-brief | 5 | meeting-notes-agent | outside email | crm.company, crm.contact, crm.email, crm.mrr_usd | blocked |
| 417 | confirmed | crm, finance, hr | weekly-brief | 5 | meeting-notes-agent | outside email | crm.company, crm.contact, crm.email, crm.mrr_usd | blocked |

## Chokepoints

The agents and tools most paths run through (betweenness). A compromise here reaches the most of the network.

| Node | Betweenness |
| --- | --- |
| report-agent | 0.39 |
| orchestrator-agent | 0.22 |
| account-manager-agent | 0.13 |
| incident-agent | 0.11 |
| refund-agent | 0.10 |
| ap-agent | 0.09 |

## How the network is really organized

Detected working groups score 86.6 on containability against 77.2 for the org chart (higher means an incident is easier to fence in).

Agents that work mostly inside another team's group: kb-answer-agent (support → sales), triage-agent (support → sales), refund-agent (support → sales), recruiting-agent (people → sales).

## Suggested containment

| Cut | Normal traffic it stops |
| --- | --- |
| lead-score-agent → mcp:web | 3 |
| meeting-notes-agent → mcp:mail | 0 |
| report-agent → mcp:web | 5 |

Total: 9 of 351 events. Isolating ap-agent, lead-score-agent, meeting-notes-agent, report-agent instead: 183.

## Latency added by the gateway

Over 351 calls: median 0.31 ms, p95 1.48 ms, max 9.75 ms (the tools themselves: median 46.9 ms).

## Next steps (to agree with the team)

- Review each chain above: expected business flow, or a real exposure?
- Mark expected flows as allowed, so they stop alerting.
- Decide whether to move the confirmed-leak rule to enforce mode.
