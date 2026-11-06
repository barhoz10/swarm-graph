# Overnight plan (2026-11-06, 04:00 to 09:00)

The user approved, before sleep, autonomous work in this window with the full token budget, "everything from market research to the POC". Ground rules:
- Everything runs locally on 127.0.0.1, with fake data only.
- Overnight work goes on branch `night-2026-11-06`, committed and pushed to the private repo github.com/barhoz10/swarm-graph. main is not touched; the user merges in the morning.
- Nothing that belongs to the user: no outreach or messages to people, no spending, no accounts, no final positioning decisions (recommendations only).
- Stop the swarm (`./run.sh down`) when done.

## Already done (before 04:00)
- Demo mode (`./run.sh demo`), apply-cut button, alert destinations. Verified end to end
- Scale test up to 2,000 synthetic agents, sampled betweenness. docs/scale-results.md

## Budget plan, by time (about 5 hours, 100% of the window)

| Time | Track | Work | Share |
| --- | --- | --- | --- |
| 04:00 to 04:45 | POC | Paraphrase check: a local model grades "possible" alerts off the hot path (likely / unlikely + reason). Tested on real payloads | 15% |
| 04:45 to 05:45 | Research | Open questions: Cyberhaven and Zscaler, detail on cross-agent tracking; competitors still missing (Pillar, Straiker, Protect AI, Operant, Aim, Lasso); pricing; who publicly runs multi-agent systems in production (design-partner candidates) | 20% |
| 05:45 to 06:45 | POC | ContextForge: read the plugin framework, design note, plugin spike if the API allows it | 20% |
| 06:45 to 07:30 | POC | Local proxy mode for developer machines (the bypass objection), plus auto-cut on confirmed leaks behind a flag | 15% |
| 07:30 to 08:15 | Business | Update the thesis doc; a 2-minute demo script for recording; a one-page pitch draft; an outreach list of communities and target profiles (drafts only, nothing sent) | 15% |
| 08:15 to 08:45 | Wrap-up | MORNING.md: what changed, results in numbers, decisions for the user. Push | 5% |
| reserve | | Fixes, reruns | 10% |

If a track finishes early, the time goes to the next one. If something breaks, fix it before moving on.
