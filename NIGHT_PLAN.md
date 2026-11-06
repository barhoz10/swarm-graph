# Overnight plan (2026-11-06, 04:00 to 09:00)

Approved by the user before sleep: work autonomously in this window. Ground rules:
- Everything stays local on 127.0.0.1, fake data only.
- Overnight work goes on branch `night-2026-11-06`, committed and pushed to the private repo github.com/barhoz10/swarm-graph. main is not touched; the user merges in the morning.
- No decisions that belong to the user (positioning, outreach, spending money).
- Stop the swarm (`./run.sh down`) when done.

## Work, in order of value

1. **Demo mode** for a 2-minute screen recording in the morning
   - `./run.sh demo`: a clean, deterministic story: normal work, a cross-agent chain through a shared doc, a confirmed leak blocked, the suggested cut
   - Dashboard: an "apply cut" button (calls `/cut`), an incident panel that tells the story in plain words
2. **Scale test** without LLMs
   - Synthetic swarm: hundreds of agents in departments with hubs, sending calls and messages straight to the gateway
   - Measure: gateway latency under load, `/graph` compute time, containability stability across seeds
   - Answers whether containability can go in the pitch
3. **Paraphrase check** for "possible" alerts
   - A small local model reads the payload next to the private values and says whether it reveals them in other words
   - Runs after the call, never on the hot path. Upgrades possible to "likely" with a reason
4. **ContextForge plugin**: read IBM ContextForge's plugin framework, write a short design note, a skeleton if the API is clear
5. **MORNING.md**: what changed, results with numbers, what to decide
