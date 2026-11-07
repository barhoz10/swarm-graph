# Research Options: Security for Autonomous Agent Networks

**Status:** Founder discussion map / hypotheses; not a change to the current approved product or roadmap.  
**Date:** 2026-11-07  
**Companion deep dives:** [Influence-to-Action Security](influence-to-action-research.md) · [Agent Evolution / RSI and CISO buying wedge](agent-evolution-ciso-wedge.md) · [Preserved Safe Autonomy Strategy](safe-autonomy-strategy.md) · [Buyer, budgets and value validation](buyer-budget-and-value-validation.md)

## TL;DR

**Do not collapse GENTERNET into only DLP, only generic anomaly detection, or only RSI.** The larger thesis is **security of emergent, changing collective behavior** in networks of autonomous agents. Sensitive data is just one asset; **instructions, beliefs, claimed authority, tools, control-plane integrity, business actions and evolved capabilities** also propagate or compound.

Keep distinct, testable options:
1. **Influence-to-Action / Authority Flow:** untrusted or incorrect inputs become decisions and operational authority across agents, even without a secret leak.
2. **Swarm Behavioral Security:** detect coordinated unauthorized actions, lateral movement, external infrastructure abuse, sandbox-boundary violations and runaway task/spawn loops.
3. **Agent Evolution / RSI Security:** track agent-created code, skills, harness changes, replication and descendants; quarantine a compromised lineage without losing the entire fleet.
4. **Business-Aware Swarm Control:** calculate enforceable responses that reduce risk **and** preserve valid business work — the shared economic outcome across all options.
5. **Longer-term research bets:** Hidden Influence Graph / Swarm MRI, Swarm Collider / Immune Lab, counterfactual safety testing and proactive topology redesign.

**GTM hypothesis (not a decision):** CISO is often the security sign-off or co-buyer, **not automatically the budget owner**. Test CTO / VP Engineering / Head of AI Platform as operational champions and possible economic buyers for safe AI evolution; map CIO / CAIO budgets where enterprise AI rollout is the funded program. See [buyer, budget and ROI framework](buyer-budget-and-value-validation.md).

**CISO north star:** **more consequential autonomous work safely approved and completed, with faster, narrower containment and evidence of what was actually controlled**. None of these new capabilities are shipped today.

## ACTION ITEMS

1. **Do not announce a pivot.** Keep existing DLP/poisoning/collective-risk product definitions intact pending founders' decision and five qualified customer conversations.
2. **Rank buying triggers from the buyer's actual incidents and blocked rollouts**, not future AI-catastrophe narratives. For each interview, get a named workflow, current controls, owner, cost of the problem, and funded next step.
3. **Select one narrow test per promising option:** influence-to-action in refunds or IT changes; coordinated external-abuse or unauthorized tool access in coding-agent fleets; descendant revocation after a compromised harness/skill.
4. **Always compare** (A) realistic existing EDR/NDR/IAM/CI/gateway controls, (B) broad shutdown, and (C) proposed graph-aware controls. Show **incremental** value or reject the hypothesis.
5. **Preserve measurements honestly:** existing PoC proves local synthetic sensitive-data tracking and egress blocking, *not* RSI control, semantic influence attribution, general anomaly detection or business-optimal containment.
6. **Decide after five conversations:** deep pain + distinct gap + budget owner + two credible pilot commitments, or narrow/stop; do not expand the codebase to implement all these directions simultaneously.

## 1. Candidate problems and immediate CISO purchase trigger

| Research option | What can go wrong | Painful buying trigger | First narrow product |
| --- | --- | --- | --- |
| **Influence-to-Action** | External/internal source becomes false approval, inherited goal, unsafe plan or shared-memory premise | A named refund, deployment, customer or production workflow was blocked or caused a near miss because the origin/authority of an instruction cannot be checked | Source/authority lineage + action-bound verification + targeted hold |
| **Swarm Behavioral Security** | Many agents coordinate unapproved access, external calls or work outside assigned tasks; each action seems ordinary | Live agent fleet is hard to distinguish from insider-like misuse and cannot be partially contained | Runtime + task + network correlation; task-scoped external-action control; selective isolation |
| **Evolution / RSI** | Agents modify their code/skills/evaluators, replicate or spread compromised derivatives beyond what was reviewed | Autonomous coding factory cannot safely promote changes, or responders cannot enumerate/revoke every affected descendant | Independent mutation/promotion gate + descendant impact/revocation |
| **Business-Aware Control** | Generic response kills the whole agent fleet, stopping revenue/engineering work | Actual incident or approval process requires a less disruptive enforceable alternative | Workload-aware containment plan + approval/replay + measurable jobs preserved |
| **Autonomy Safety Simulation (later)** | New agent workflows enable unknown composition of capabilities or common-mode failures | Security review prevents launch despite substantial quantified business value | Counterfactual replay and risk/throughput frontier for one workflow |

**Do not assume these are five purchasable products.** The eventual company could pair one deep detection/reasoning core with an enforcement and business-impact control layer. Customer discovery decides the entry point.

## 2. The unifying graph: more than who talks to whom

Use a **temporal, typed, multi-layer graph**:

- **Identity & capability:** agents, their owners, tools, permissions, runtime and delegation edges.
- **Task & business effects:** goals, approved business objects, workflows, actions, impacted systems and aggregate budgets.
- **Influence & provenance:** source trust, data/memory versions, summaries, decision references and *level of evidence* for adoption.
- **Behavior & topology:** communications, tool calls, external endpoints, suspicious coordination, retries, spawn chains, sandbox boundary attempts.
- **Evolution:** agent/harness versions, generated skills, builds, CI policy changes, model/config changes, descendants and deployments.
- **Enforcement & dependency:** which specific identity/network/CI/API control can block which edge, and which legitimate business tasks each block affects.

**Three different claims:** observed events; policy/reachability possibilities; inferred or experimentally tested influence. Never merge these into a single unexplained risk score. A signed lineage record verifies a record's integrity, **not** semantic correctness or intent.

## 3. Graph science worth testing (not a promise of uniqueness)

| Mechanism | Why it is useful | What it must *not* claim |
| --- | --- | --- |
| Temporal reachability and typed attack paths | Discover source-to-action exposure and unexpected collective capabilities | "Every reachable path will execute" |
| Shared-source attribution, trust-dependency structure, source independence | Detect circular validation and fake consensus among apparently independent agents | "We proved the agents believed the source" |
| Dynamic communities / coordination motifs / process graph deviations | Detect synchronized cross-agent activity and runaway loops | "A new community proves attack" |
| Evolution DAG + transitive descendant closure + capability diffs | Find all **observed** derivative runtimes affected by one bad skill/harness | "We found uninstrumented copies" |
| Weighted graph cuts + enforceable action mapping | Propose limited isolation rather than fleet shutdown | "Few blocked events = low business impact" |
| **Swarm MRI / Hidden Influence Graph** | Controlled cloned replay changes one source and compares downstream decisions | Production counterfactual certainty |
| **Swarm Collider / Immune Lab** | Search for previously unknown multi-agent failures in instrumented safe sandboxes | Extrapolating lab-only emergent behavior to every enterprise |
| Agent topology / capability restructuring | Proactively separate high-risk dependencies or reroute tasks | Guaranteeing safety without verified enforcement |

**Scalability principle:** keep synchronous checks deterministic and small (identity, budget, approval, policy). Compute heavy communities, diffusion, graph cuts, lineage sweeps and counterfactual experiments off the hot path. The current repo's synthetic graph timing is **not** an RSI/behavior analytics benchmark.

## 4. Compelling demos across hypotheses

**Demo I — From influence to action:** an external support ticket falsely claims Finance approval; the claim appears in a shared runbook; multiple refund agents propose sub-threshold payments that exceed the per-case limit. Prevent unauthorized approval and cumulative overspend, preserve legitimate tickets. Caveat: existing payment controls may already solve the cap — show why multi-agent provenance adds value.

**Demo II — Emergent coordination:** coding agents suddenly route activity toward unrelated external resources and spawn unapproved subwork after exposure to a shared artifact. Correlate the task and influence source across agents, compare with EDR/NDR alerts, and isolate *only* affected tasks/endpoints. No real external attack traffic in the demo.

**Demo III — Agent evolution:** a coding agent changes its harness and evaluation workflow, then the changed artifact is copied to multiple workers. Trace descendants, catch unauthorized promotion of changes to oversight controls, prevent/undo safe-to-reverse deployments, and keep unaffected builds operating. Compare against Git branch protection, CI provenance, IAM and EDR.

The most convincing buyer moment across all three is not a giant graph: **"Here is what changed, which business workflows are at risk, which protective action is enforceable, and what legitimate work remains running."**

## 5. What we should sell vs what remains research

**Potential product wedge now:** **Agent Change & Influence Control** in autonomous software-development fleets, if buyers face verified risky agent-generated changes and lack cross-runtime provenance. Alternate wedge: **Swarm Incident Containment** for already-operating high-impact agents, if the organization has experienced costly broad shutdown.

**Research incubator:** RSI/self-replication outside permitted environments; emergent hostile swarms; hidden causal influence mapping; fully automated topological optimization; universal proof of safe autonomous behavior. Interesting but not a basis for near-term guaranteed revenue.

**CISO positioning options to test:**
- **Operational / immediate:** "When your AI agents change their own tools or start acting beyond their assigned jobs, know every affected descendant and stop the risky lineage — without stopping the AI factory."
- **Influence / business:** "Prevent unverified instructions from turning into authorized business actions as work moves across AI agents."
- **Umbrella / vision:** "Understand and control the emergent behavior and evolution of autonomous agent networks."

**Differentiation must be demonstrated, not asserted.** Agent registries, runtime security, IAM, CI supply-chain checks and graph-based attack paths already exist. The product must win on a concrete *cross-agent, cross-platform* gap, enforceable response, and **business work preserved**.

## 6. Decision hygiene and proof gates

**Current proof:** synthetic cross-agent data-lineage and gateway-level leak blocking, measured locally; no validated RSI, influence-causality, external coordinated-threat or business-optimization protection.

**Minimum customer qualification:** organization has deployed autonomous agents that can execute consequential work or generate/modify artifacts consumed by production; its stack crosses meaningful trust boundaries; it has an actual blocked launch, incident, audit finding or expensive review process.

**Discovery outcomes:** buyer shows existing gap and agrees to a measured pilot; buyer already solves it with existing tooling; or agents are not sufficiently autonomous for these threats to matter. Record all three. Do not count "interesting" as demand.

**Governance:** retain [product-spec.md](product-spec.md), [strategy-definition.md](strategy-definition.md) and the preserved original [safe-autonomy-strategy.md](safe-autonomy-strategy.md) unchanged pending explicit founder decision. These are **options**, not a unilateral roadmap rewrite.
