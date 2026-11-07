# Influence-to-Action Security: When Agent Networks Promote Untrusted Inputs into Authority

**Status:** Research / strategic option for founder review — not an implemented feature or an agreed pivot.
**Buyer mapping:** CISO for security sign-off; business workflow owner and AI Platform for operational ROI; see [Buyer, Budget and Value Validation](buyer-budget-and-value-validation.md).  
**Date:** 2026-11-07  
**Related:** [Strategic options](agent-network-research-directions.md) · [Agent evolution / CISO wedge](agent-evolution-ciso-wedge.md) · [Product spec](product-spec.md)

## TL;DR

**Core risk:** A source of information, instruction, goal, or mistaken assumption influences multiple agents, becomes a trusted plan, and triggers unauthorized or unsafe *business actions*. The source might be external (web page, ticket, email, A2A peer, skill) or internal (shared memory, another agent's summary, faulty runbook). Malicious intent is **not** required. A prompt-injection detector or a per-agent allowlist does not necessarily show which downstream decisions depend on which sources.

**Candidate value to a CISO:** "Show me how unverified information could turn into operational authority across agents, block the high-impact action when that authority is missing, and preserve the legitimate workflow."

**Technical wedge to test:** source and authority provenance + temporal influence graph + independently verifiable approval/budget limits + targeted action containment. **Don't sell automatic proof of causal influence:** logs can show exposure and propagation; adoption and counterfactual causation are harder.

## ACTION ITEMS

1. During the five planned customer conversations, request one **specific** high-impact agent workflow where untrusted input, propagated misinformation or another agent's instruction could affect an approval, payment, deployment or customer communication.
2. Map existing approval controls (IAM, Git/CI, business-system limits, gateway guardrails, EDR), and insist on a failure that they do not already stop.
3. Design the first replayable demo: **source -> summary/shared state -> decision -> attempted business action**. Track known ground truth and compare against ordinary per-tool controls and broad shutdown.
4. Record confidence levels separately: observed exposure, forwarding, explicit decision link, verified authority, actual attempted/executed action. Do not call an exposed agent "infected".
5. Pair every security metric with business impact: unsafe actions prevented, safe tasks completed, false holds, time to remediate, and unknown/unmonitored paths. Defer engineering until the interview gate.

## 1. Why 'influence' is bigger than secrets or prompt injection

Information transfer is not the only thing that flows. Agent B may inherit agent A's *assumption*, *plan*, *claimed approval* or *goal*. Agent C may trust that summary because it appears in an internal artifact or is repeated by several agents. The trust elevation may be the security failure.

| Phenomenon | Network behavior | Example of impact | Candidate control |
| --- | --- | --- | --- |
| **Authority laundering** | External request is repeated as internally approved instruction | Unauthorized refund or production change | Authenticated, action-bound approval; no trust-by-repetition |
| **Decision contamination** | Incorrect assumption becomes shared plan | Incorrect customer entitlement or dangerous remediation | Preserve premises, require independent evidence for sensitive actions |
| **False consensus** | Multiple agents agree but cite the same underlying source | Unjustified confidence in decision | Deduplicate provenance; require source-independent quorum |
| **Persistent memory poisoning** | A changed runbook/knowledge item influences later agents | Long-lived operational drift | Versioned shared artifacts; trace affected decisions and quarantine the specific version |
| **Capability / authority delegation** | An agent passes a task to others whose combined abilities reach a protected system | Collective privilege or separation-of-duties failure | End-to-end authority binding; constrain delegation at execution |
| **Coordinated external abuse** | Many agents act toward unapproved external targets | Third-party disruption or policy violation | Workflow/target-level budgets, verified purpose, network and runtime enforcement |
| **Cross-generation influence** | Untrusted content alters a skill/harness and is inherited by new agents | Changed tools, approvals and descendants | Artifact provenance + independent release gate + lineage-aware containment |

## 2. Evidence levels: distinguish risk, propagation and actual causality

| Level | Evidence | What we may claim |
| --- | --- | --- |
| **E0 — Exposure** | An agent read or received the source | It was exposed. Not that it obeyed or adopted anything. |
| **E1 — Transmission** | The source, a reference, or a derived artifact passed to another agent | The material propagated. Not that the recipient trusted it. |
| **E2 — Decision linkage** | A plan cites it, or a distinctive source-derived field appears in action arguments | A stronger link; sometimes coincidental or incomplete. |
| **E3 — Authenticated authority / controlled counterfactual** | A valid signer approved this exact action; or a controlled replay demonstrates reproducible dependence | Verifiable authorization or experimental dependence within the tested scope — different properties, never interchangeable. |
| **E4 — Consequential action** | Trusted runtime/API records attempted or executed operation | The attempted/actual effect; basis for inline enforcement. |

**Important correction to the current product direction:** copying a value from an untrusted document into a tool argument is one useful signal of adoption; it is neither necessary nor sufficient to prove influence. An instruction to disable checking may produce no unique copied value. Conversely, an ID match may be coincidental. Signed provenance can prove who recorded a transfer, not that a claim is true or causally decisive.

**The practical protection can succeed even without proving E3 causal influence.** If a high-impact action lacks valid authorization or violates a business-level constraint, stop it at the enforcement point. Use influence evidence for explanation, triage and narrower containment.

## 3. Concrete CISO scenario: a compromised operational claim

**Hypothetical:** An external ticket claims Finance approved an exceptional refund. A support agent summarizes it into internal shared memory; planner agents treat the summary as authoritative and delegate several sub-threshold refunds. The business process has a $500 per-case cap; individual worker calls are below $200. Multiple workers attempt four $175 refunds.

**What must be demonstrated:** the first exception requires **independent, verifiable approval**; the third $175 refund must fail atomically because $350 + $175 exceeds $500; unaffected cases keep operating. A simple existing per-case payment control may already solve the budget problem — therefore demonstrate **additional** value from source-to-decision trace, cross-agent coverage, and targeted recovery or do not claim differentiation.

**Risk/outcome view:** origin and trust of alleged approval; explicit decision linkage versus mere exposure; agent/task propagation map; exact attempted actions; policy enforced; legitimate customer cases completed; false interruptions.

## 4. Graph methods and time budgets

| Mechanism | Question | Execution posture |
| --- | --- | --- |
| **Temporal provenance + source deduplication** | What can be traced back to the same instruction or assumption, despite many summaries? | Incremental event updates; offline review when ambiguous |
| **Temporal reachability** | Which agents and sensitive operations are reachable from a source, given timing and capabilities? | Fast local queries or precomputed indexes, with unknown edges called out |
| **Diffusion / contagion estimates** | Is anomalous material spreading unusually fast? | Streaming alerts with calibrated false positives; propagation != adoption |
| **Community / coordination motifs** | Is a group forming or acting outside its approved task purpose? | Background windows, not the inline critical path |
| **Conditional influence probes ('Swarm MRI')** | Which decisions change when one source changes in a *safe cloned replay*? | Asynchronous experiments; not live modifications |
| **Constrained containment / min-cut** | Which enforceable edge or capability restriction reduces exposure at the smallest estimated cost to valid work? | Incident-time recommendation, then verified policy action |

**Latency strategy:** do not run heavyweight graph algorithms inside each privileged tool call. Inline: verified identity, action-bound approval, shared business-object budgets, allow/deny policy. Background: graph updates, influence inference, coordination motifs and counterfactual replay.

**Observability risk:** direct APIs, shell/skills, browser activity, external runtimes, uninstrumented A2A and missing context may evade the gateway. A graph of *observed* paths cannot prove all paths safe.

## 5. Where the CISO might actually spend money

**Not the pitch:** "We detect anomalous influence in swarms."

**Test the pain:** "A legitimate business process may rely on an unverified instruction that has been laundered through several agents. Our product reveals the full approval chain, stops the one unauthorized action at its trusted execution boundary, and keeps the rest of the work running."

This is compelling **only when** the buyer has a live or blocked high-impact workflow; the existing stack does not already enforce the relevant authority and cumulative limits; and we can demonstrate better retained business throughput than broad isolation.

**Buyer:** CISO sponsor + AI Platform / business workflow owner + SOC/DevSecOps operator. **Status today:** research thesis only; existing prototype implements sensitive-value lineage and egress blocking, not semantic influence detection or production-grade trusted action approval.
