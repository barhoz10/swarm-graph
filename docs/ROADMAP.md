# Roadmap: fast (written 2026-11-06)

**Rule: no new features until 5 conversations are done.** Every step has a gate; a missed gate changes the plan, not the date.

## Days 1–2: fix what would embarrass us
- **Task context is caller-chosen** (review finding 1). Add a per-agent floor of recent private values, so a new ctx id doesn't drop taint. Merge taint on context reuse (finding 6).
- **False blocks on ordinary numbers** (findings 2, 3). Exact matching by default; tolerance only for rounded forms; no tolerance on the reversed view.
- **Units glued to numbers** ("1840000usd", finding 5).
- **Containment through a server that is both source and exit** (finding 4).
- **The latency claim** (finding 8). Pool MCP sessions and measure end to end against a direct client. Update the deck with the honest number.
- Gate: `./run.sh checkall` green, plus a test for each fix.

## Days 2–3: package the story
- Record the 2-minute demo video (`docs/demo-script.md`).
- Deck: name and contact on the last slide, the corrected latency, one picture of the live graph.
- Merge `night-2026-11-06` into main.

## Days 3–7: 5 conversations (the real milestone)
- Who: people running 10+ agents on MCP or A2A. Platform engineers, SOC automation, AI platform teams.
- Where: friends and Israeli contacts first, then the ContextForge and Lasso communities (`docs/outreach-drafts.md`).
- Ask one question: "Would you install this in monitor mode for two weeks?"
- **Gate (day 7):**
  - 2 or more say yes: go to pilots.
  - Everyone says "interesting" but no one says yes: change the angle (sell to agent-platform vendors, or lead with SOC containment).
  - Nobody runs multi-agent in production yet: timing is early. Keep the prototype, and go back in 2 months.

## Weeks 2–4: first pilot (only if the gate passed)
- Install in monitor mode on their gateway (`docs/pilot-guide.md`).
- Build what they need, nothing else: agentgateway (ExtMCP) if they run it, Redis state if they run replicas.
- Day 8 and day 14 reports from `pilot_report.py`.
- **Gate:** one real multi-hop chain found that their tools didn't flag, or a clear "no".

## Month 2: decide
- Pilot found something, and they would pay: raise a pre-seed on the pilot story.
- Pilot found nothing: the problem is too early or too rare. Decide whether to pivot or wait.

## Open decisions (yours)
- Open-source the ContextForge plugin (community presence) vs keep it private.
- Report the Lasso bug upstream (opening for a conversation).
- Approve downloading agentgateway and third-party MCP servers for testing.
