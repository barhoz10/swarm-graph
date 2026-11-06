# Swarm Graph: one-page pitch (draft)

*Draft for review. Numbers are from the local prototype with fake data, labelled as such.*

## Secure the swarm. Unlock autonomy.

Companies now run networks of AI agents that read company data, message each other, write shared documents, and act: send email, pay, change settings and permissions. A CISO is asked to let these agents run on their own in production. Today's tools check one call, one agent or one app at a time, so the risks that travel across agents are invisible:

1. **Leak chain.** Payroll goes from HR to one agent, into a shared doc, and another agent emails it outside. Each step looks normal.
2. **Poisoning.** A hidden instruction in a customer email passes from the triage agent to the refunds agent to the payments agent, and ends in `approve_payment` to the attacker's account.
3. **Collective risk.** Several agents each make a small, allowed change, and together they weaken the WAF.

## What we do

One graph of the agent network, and one engine that covers all three. We **ride on what the customer already has** and don't replace it: classification from their DLP, inventory from their discovery tools, permissions from their IdP, traffic from their gateways. What we add is the chain, its full context, and a precise response: block the one risky action, cut the cheapest connection, or hold it for approval, while the rest of the work keeps running.

## Not another DLP, not another gateway

DLP asks "is there private data in this message?". We use its answer and add which chain carried it and what to cut. For poisoning and collective risk, DLP doesn't apply at all. We run as a plugin inside the gateways companies already use (IBM ContextForge and Lasso today), not as one more gateway.

## Proof so far (prototype, fake data, leak chain)

| What | Result |
| --- | --- |
| 32 real LLM agents, 8 real MCP servers, 80 ordinary tasks | 6 of 6 blocks were real leaks |
| Surgical cut vs isolating agents | 9 normal events stopped vs 183 (20 times less disruption) |
| Labelled leak set (30 cases, two detection layers) | 19 of 19 leaks caught, 0 false alarms |
| Gateway overhead, end to end | +0.86 ms median, +0.85 ms p95 per call |
| Scale (synthetic, 2,000 agents) | Graph computed in 0.6 s |

Poisoning is the next demo, on the same engine in reverse. Collective risk follows, in one narrow scenario first.

## Why now, and why us

- Microsoft reports visibility into more than 500,000 agents inside the company. Orchestrating multiple agents went from 9% to 18% of large US companies in one quarter (KPMG AI Pulse, Q2 2026).
- Cross-agent attacks are documented: AppOmni's second-order prompt injection in ServiceNow Now Assist; malicious skills in ClawHub.
- Two founders: one built the prototype end to end; the other brings a PhD in cryptography, full-time industry experience and a MAFAT background.

## Ask

- 3 to 5 design partners running agent workflows with sensitive data or high-impact actions: a 2 to 4 week pilot in monitor mode on their gateway. Success = a real chain their tools missed, with no latency the agents notice.
