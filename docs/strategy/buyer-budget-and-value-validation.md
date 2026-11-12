# Buyer, Budget, and Value Validation for GENTERNET

**Status:** Go-to-market hypotheses for founder review, not a committed ICP, buyer decision, pricing policy, or validated customer result.  
**Date:** 2026-11-07  
**Related:** [Research options](agent-network-research-directions.md) · [Agent evolution wedge](agent-evolution-ciso-wedge.md) · [Influence-to-Action](influence-to-action-research.md) · [Current strategy](strategy-definition.md)

## TL;DR

**Do not default to the CISO as the sole economic buyer just because this is security.** The CISO is a crucial risk owner and possible veto holder, but the **CTO, CIO, VP Engineering, Head of AI Platform or Chief AI Officer** may own the rollout, realize the operational upside, and fund the control that makes it possible. Role and budget authority vary by company; discover them, do not infer them from job titles.

**Lead with a stalled or costly business decision:** "We want coding/agent systems to generate and deploy more improvements, but cannot approve the pace, trace derived changes, or isolate unsafe descendants without broad shutdown." Position **Agent Evolution Assurance** as an *option* to unlock a measured rate of safe autonomous change—not an all-purpose defense against speculative runaway RSI.

**Maintain alternate wedges:** if buyers are more concerned about untrusted influence becoming authorized actions, sell an **Influence-to-Action** control; if an existing fleet suffers risky coordination and costly shutdown, investigate **Swarm Incident Containment**. The umbrella remains **safe autonomous business throughput at controlled risk**.

**Value to prove:** more **verified safe improvements** reaching approved environments, fewer reviewer hours and production delays, complete and faster *observed* descendant containment, and fewer legitimate workloads interrupted. A useful budget requires a real workflow owner, a buying trigger, current-tool gap, and agreed pilot thresholds.

## ACTION ITEMS

1. **Map three people for each opportunity:** (a) operational pain owner, (b) security sign-off/veto holder, (c) actual economic buyer / budget controller. Ask who signs vendor contracts, who can release new funds, and whether funding comes from security, engineering, IT, AI platform or transformation.
2. **Qualify five organizations:** prioritize autonomous software factories, agentic DevOps, AI platform teams and frontier AI research groups already producing agent-authored code, tools or harnesses; include a CISO or AppSec/DevSecOps owner in each evaluation.
3. **Ask for a concrete blocker or incident:** a release denied, a compromised shared agent skill, an audit finding, a costly manual approval queue, a rollback, or an inability to enumerate impacted descendants. Collect case counts, hours, affected jobs, existing tooling, and a named owner.
4. **Pilot only one narrow wedge:** independent release gate + cross-agent/cross-runtime descendant provenance for self-modifying tools/skills, **or** cross-agent authority verification for influence-driven actions; decide using actual buyer evidence.
5. **Compare three controls:** A = realistic existing Git/CI/IAM/EDR/agent-security stack; B = manual-only approvals or fleet shutdown; C = proposed GENTERNET control. Measure incremental *security outcomes* and *business throughput* with a pre-agreed safety threshold.
6. **Use qualified pipeline as the decision gate:** 2 of 5 customers agree to a scoped pilot with named technical owner, measurable acceptance criteria and identified budget route; otherwise reconsider segment/problem before new engineering. Do not count "interesting" as purchase intent.

## 1. Who buys vs who authorizes vs who suffers

| Persona | Likely role in deal | Pain / desired outcome | Evidence and question to qualify |
| --- | --- | --- | --- |
| **Head of AI Platform / Agent Infrastructure** | Strong technical champion; sometimes budget owner | Shipping and operating agent fleets, runtime integrations, broken provenance, self-updating tools | "Show the agent deployment and change-approval path; which gaps block rollout?" |
| **CTO / VP Engineering** | Often executive sponsor/economic buyer for coding-agent productivity | More safe changes per week, shorter lead time, less manual review and outage cost | "What is the economic impact of the review queue and failed releases?" |
| **CISO / Head of Product Security** | Security sponsor, co-buyer, or mandatory approver | Unreviewed changes, modified oversight controls, inherited compromise, accountable rollback | "What must be demonstrated before you approve more agent autonomy?" |
| **CIO / IT leadership** | Economic buyer when rollout is enterprise-wide | Scaling automation without adding unacceptable operational risk and infrastructure complexity | "Which AI rollout budget already exists, and who can authorize it?" |
| **Chief AI Officer / VP AI** | Sponsor or economic buyer when AI transformation has its own budget | More workflows move from lab to production with measurable ROI | "Which deployment is currently on hold and how much is the delay worth?" |
| **DevSecOps / AppSec / Security Engineering** | Hands-on validator and implementation owner | Fit with existing Git approvals, CI provenance, EDR, IAM; low false blocks | "What can current tools already prevent, trace, and revoke?" |
| **CFO / COO / business unit owner** | Value validator / co-sponsor for costly processes | Cost of delays, production incidents, unsafe automation, manual rework | "Which P&L line improves if controlled autonomy is unlocked?" |

**Important:** budget, organizational veto, platform ownership, and economic benefit are **different powers**. A CISO can approve security but lack free budget; a CTO can own the ROI but need mandatory security approval. Validate actual reporting and procurement structure per account.

## 2. Segment-specific sales motion (hypotheses)

| Target segment and trigger | First outreach | Bring in | Positioning / potential budget |
| --- | --- | --- | --- |
| **Autonomous coding factory** generating code, harness or skills at meaningful volume | Head of AI Platform / VP Engineering | CISO + DevSecOps | Engineering productivity or AI platform budget; "ship more independently verified improvements with less review toil" |
| **Security-blocked privileged agent workflow** (deployments, identity, financial approvals) | CISO + workflow owner jointly | CTO/CIO / platform lead | Security + platform budget; "authorize this named workflow with verifiable action limits and source authority" |
| **Compromised shared skill/harness or hard-to-isolate fleet** | CISO / Incident Response lead | Engineering owner + platform | Security response budget or incident remediation; "know and quarantine every *observed* affected derivative without indiscriminate downtime" |
| **External agent interaction / influence-driven decisions** | AI Platform + business process owner | CISO/AppSec | Business-automation + security budget; "stop unverified instructions from becoming approved consequential actions" |
| **Frontier model/R&D lab with recursive self-change** | Research infrastructure lead / Head of Safety Engineering | CISO / technical leadership | Research platform or safety budget; **small, specialized early market**; sell controlled evaluations and version trust, not 'stop AGI' |
| **Generic enterprise with chatbots but no agent code changes** | **Deprioritize** | — | Low urgency for evolution defense, despite theoretical risk |

**Suggested initial motion:** champion-led technical discovery with AI Platform / engineering **plus** early CISO review, not an isolated CISO cold pitch. Pursue CISO-first only when there is a security incident, audit deadline, unacceptable current risk, or clear executive veto of an otherwise valuable rollout.

## 3. Where money could come from

**Candidate budget lines (confirm individually):** Security software / AI security; Engineering Productivity / DevEx; AI Platform infrastructure; CIO-led transformation; AppSec/DevSecOps tooling; incident response remediation or business-unit automation.

**What not to infer:** Global cybersecurity spending or the average security-to-IT budget ratio does not reveal a company's accessible budget, new vendor spend, or buyer approval threshold. Existing spend is often contractually committed. AI budgets can live outside the CISO organization. Do not label any persona "the richest" without account-specific evidence.

**Budget discovery script:** "If our pilot cuts safe-change review time without increasing release risk, whose KPI improves? Which existing program would buy it? What approval threshold and procurement steps would apply? What initiative would be displaced, or which new budget could be justified?"

**Commercial hypothesis:** a cross-functional purchase is attractive only when *one owner* is accountable for the measured improvement and someone owns the funds. Avoid 'two buyers' becoming 'no buyer'.

## 4. Value engineering: outcome, not futuristic fear

### What can be measured now (L1–L2)

- **L1:** agent-generated code / configuration / skill changes proposed, reviewed, approved, deployed, rejected and rolled back.
- **L2:** agent-modified harnesses, tools, CI policies, evaluation files and subagent definitions, plus derived artifact lineage.
- **L3:** multi-generation improvements and inherited changes under controlled experiment; plausible research and specialized customer pilot.
- **L4:** unbounded RSI, autonomous superintelligence or universal self-replication defense — **not a product claim or revenue assumption**.

**Evolution Assurance hypothesis:** versioned agent/artifact/skill lineage + independently controlled tests and approval + capability deltas + targeted descendant quarantine. Cryptographic provenance validates artifact origin/integrity, **not semantic safety**. The evaluator and enforcement cannot be editable by the agent under test.

### Measured KPIs: buyer, baseline and counterfactual

| Metric | Financial or security interpretation | Required caveat |
| --- | --- | --- |
| **Cost per verified safe improvement** | Compute + reviewer labor + remediation per change that passes independent safety and quality checks | Must hold the same safety bar and comparable workload |
| **Safe promotion rate** | Ratio of proposed changes approved and deployed without a known unsafe regression | Define holdout checks, observation window and ground truth |
| **Manual review time saved** | Reviewer minutes before/after; annualized opportunity cost | Freed capacity is not necessarily realized cash savings |
| **Lead time to production** | Hours from proposed agent change to independently approved deployment | Measure delays caused by controls vs other blockers |
| **Unsafe promotion attempts blocked** | Verified policy violations caught before release | Compare with what existing Git/CI gates already stop |
| **Descendant coverage and recall** | Known-ground-truth affected skills/agents/builds/runtimes identified | Unknown external/undocumented copies must be flagged as uncovered |
| **Time to containment** | Time to revoke a compromised lineage at enforceable gates | Detection/analysis alone is not containment |
| **Valid work preserved** | Legitimate jobs completed during targeted quarantine vs broad shutdown | Traffic events saved are not business outcomes |
| **False holds + added latency** | Adoption friction and operational burden of enforcement | Benchmark under concurrency, not only local loopback |

### Worked ROI example — **illustrative assumptions, not customer results**

Suppose a software factory proposes **200** agent-generated changes per week. Currently **30%** need **40 minutes** of human review: 200 × 0.30 × (40/60) = **40 reviewer-hours/week**. If a validated process reduces that share to **10%** at the **same safety and quality bar**, review demand becomes **13.3 hours/week**, saving **26.7 hours/week**. At a fully loaded **$120/hour** for **48 active weeks**, this is **~$154K/year of released engineering capacity** **before** incremental compute, platform fees, false blocks, incidents, or implementation costs. Do not call it cash savings unless spend/headcount really declines; do not attribute it to our product without controlled evidence.

A buyer should also quantify reduced release waiting time, regression incidents, blast radius, and valid agent jobs preserved. If only $154K in opportunity cost is credible, an annual subscription higher than that requires additional justified value; no arbitrary pricing claim.

## 5. Fair pilots and disconfirmation

**A (existing controls):** realistic Git branch protection, signed artifact provenance, CI approval, IAM, EDR, cloud/runtime policies and current agent-security products. **B (conservative):** manual approval of every change or shutting down a suspect fleet. **C (proposed):** evolution/influence graph + independently validated enforcement and targeted quarantine.

**Safety gate:** C must *not worsen unsafe changes released* relative to a strong A, measured on a ground-truth holdout; then quantify how much legitimate work is saved relative to B and A. Baseline A might already win. Report all false positives, blind spots, costs and the fraction of unobservable direct API / shell / external runtimes.

**Two demo variants:**
1. **Evolution / CTO-led:** agents iteratively modify skills and harnesses; one change weakens independent tests and propagates to several descendants. Show the ancestor, derivative runtimes, capability delta, failed independent gate, selective quarantine and clean builds continuing.
2. **Influence / CISO-led:** an external-origin ticket/agent message becomes a claimed internal approval and drives high-impact actions across agents. Show source provenance, verified authority gate, exact unsafe action stopped, and unaffected business workflows continuing. Do not equate reading the source with adopting it.

**No-go evidence:** no self-changing agents in use; all consequential changes already pass effective gates; affected descendants are already enumerable/revocable; ROI is marginal; or no budget owner offers a pilot. In those cases, focus on another wedge, not more speculative claims.

## 6. Initial interview scorecard

For each customer, record: industry and agent runtime; live agent count *and* actual autonomous workflows; changes to code/skills/harness/approvals allowed; named last incident or approval blockage; cost of review/downtime; existing controls and unobserved paths; economic buyer and budget source; CISO sign-off rule; pilot owner; success/failure metrics; purchase next step. Mark the most commercially important facts **observed / customer-reported / hypothetical**.

**Decision:** after five conversations, choose one wedge only if at least **two qualified buyers** commit to a scoped pilot, a measurable existing-control gap is verified, and a budget route exists. Otherwise preserve the research directions but do not pivot based on fear of future RSI.

## 7. Relationship to current GitHub strategy

This doc adds buyer and ROI analysis to **all** research options. It does **not** override [product-spec.md](product-spec.md), [strategy-definition.md](strategy-definition.md), or the [original Safe Autonomy thesis](safe-autonomy-strategy.md). The current prototype is a synthetic local cross-agent data-lineage/egress-blocking demonstration; neither evolution assurance, influence causality nor business-value optimization is implemented.

**External benchmarks require current verification before a pitch:** see [IANS security budget research](https://www.ians.com/insights/ciso-leadership/2025-security-budget-benchmark-report), [IANS budget benchmark landing page](https://www.ians.com/lp/security-budget-benchmark-report), and [GitHub artifact attestation guidance](https://docs.github.com/en/actions/concepts/security/artifact-attestations). Avoid quoting global spending forecasts as customer buying power.
