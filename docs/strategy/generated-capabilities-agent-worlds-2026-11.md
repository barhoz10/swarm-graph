# Swarm Graph x GENER.NET — Generated Capabilities and Agent Worlds

> **Status: [Research hypothesis / NOT APPROVED].** 2026-11-07. A comparative direction for founder review, not a pivot, a production promise or a replacement for [strategy-definition.md](strategy-definition.md). This work brings the long-term Generated Internet thesis into the new `swarm-graph` repository without silently changing the current product.

## TL;DR

**Commercial now:** Help a CTO / AI platform team deploy internal agents against real enterprise systems while a CISO can bound **what those agents can do collectively**, not merely observe individual calls. Lead with *safe autonomy*, a measurable business outcome. The buyer and budget owner must be discovered, not assumed.

**Technical wedge to test:** An **Agent World Compiler** turns an explicitly approved task into a minimal, verifiable **capability contract**: which agents, actions, resources, fields, amounts, duration, approvals and cross-agent cumulative limits can actually execute. It may infer *proposals* for these constraints from legacy code, API schema and approved traces, but enforcement is deterministic and at real downstream boundaries.

**Vision, not roadmap commitment:** An internet organized around **generated, task-scoped capabilities** instead of exposing the same fixed application surfaces to all participants. Eventually, verified disposable runtimes/code variants might implement these capabilities, but generated tool interfaces do not imply secure regenerated software.

**Most important strategic distinction:** The current Swarm Graph **observes flows and cuts harmful paths**. The proposed compiler **creates and constrains permitted paths before execution**. The two only belong together if their combined outcomes measurably outperform existing gateways, hand-written policies and Swarm Graph alone.

**Default recommendation:** Keep current product/GTM and the five-customer-interview gate unchanged. Run a **small side-by-side research spike**, not a multi-quarter platform pivot. No new features in the main product until the current five discovery calls, except already planned demos.

## Action items

1. **P0 — Interview before build.** In the existing first five interviews, ask for the last agent launch delayed by policy/access approval, the named workflow, current workaround, actual budget owner and time/cost of manual authorization. Separate this from the cross-agent lineage problem.
2. **P0 — Pre-register a comparator.** Test `Swarm Graph only`, `existing engine + human policy`, `generated policy/interface only`, and `combined` on the same authorized synthetic agent workflows. See [companion decision-gate plan](agent-worlds-validation-gates-2026-11.md).
3. **P0 — Benchmark incumbents.** Recreate one refund or controlled-change workflow using AWS TOLAP plus an existing policy engine, and check Microsoft/Descope/Oso positioning. Avoid reinventing a gateway, IAM, inventory or basic dynamic grants.
4. **P0 — Audit inherited evidence.** The previous GENER.NET `LEARN-AI` PoC is a promising but fragile early signal: one blind third app, substantial legitimate over-blocking, and a failed run. It is *not* evidence for production policy inference in this repo.
5. **P1 — If the first gate passes**, prototype a read-only policy proposal `task -> capability contract -> explicit review -> existing enforcement`. Require resource-level bypass protection and logable provenance.
6. **P1 — Decide explicitly** whether the viable wedge is (A) cross-agent safe autonomy as currently defined, (B) authority inference as a separate/OEM product, or (C) the integrated product. Leave software regeneration as long-term R&D.

## 1. Why the two stories can share a company

### Today's enterprise pain: valuable agents are overpowered or blocked

A CTO may want 200 agents across CRM, finance, ticketing and developer operations. Shipping faster has economic upside; a CISO cannot blindly authorize agents that read untrusted content, inherit standing privileges and take consequential actions. A single call may be permitted yet a sequence of calls/delegations and shared-memory edits may exceed business risk.

**Product question:** Can we get *more completed autonomous business tasks at the same measured acceptable risk*, with less manual integration and fewer broad shutdowns?

This is already the north-star in [safe-autonomy-strategy.md](safe-autonomy-strategy.md). The graph's existing prototype is relevant: it traces one class of data movement and selectively stops egress rather than disabling whole agents.

### Long-term internet thesis: intent-to-capability, not more obfuscation

Traditional software exports relatively durable application/API interfaces. An "Agent World" would expose a **temporary projection** of only the capabilities needed for an authorized purpose. It is not a second internet protocol, an LLM security guard or a renamed API.

> **Working thesis:** Persistent business intent. Minimal, revocable capabilities. Disposable interaction surfaces. Independently enforced effects.

If implemented faithfully, a task "refund order #123 for at most $180" can be represented as a short-lived, one-shot permission to refund **that object** by **that principal/delegation** under **that amount and cumulative limit**. The agent sees a narrow tool; the actual payment backend must deny any broader or bypass action.

**Separating the mechanisms matters:**
- **Enforcement:** actual privilege, resource, data and transaction boundaries; protects against wrong or hijacked model decisions.
- **Compilation:** transforms approved workflow policy into minimal interfaces/grants; speeds integration if it is correct and cheaper than manual engineering.
- **Graph:** tracks *actual* multi-agent data, trust, delegated authority and budget across time, including what a single tool cannot see.
- **Optional generation:** creates/rotates interface wrappers or later verified runtime implementations. Interface variety alone is not a primary security defense.

## 2. Proposed extension to Swarm Graph, not a replacement

### Existing product (evidenced / limited)

The new repo implements a **local, synthetic** demonstration: 32 Ollama-based agents, 8 MCP servers, data-value fingerprinting/taint, lineage graph and targeted egress blocking. Its second 80-task run reported 6 real leak blocks and zero wrong blocks; the local containment comparator interrupted 9 events versus 183 for broad isolation; latency benchmarks report ~0.86 ms added median per call. These are small, self-created workloads; not customer results. **Poisoning and cumulative business risk are not yet built.** See [PoC result summary](../poc_results/README.md).

Current product commitments (do not erase): multi-gateway visibility, sensitivity flow, trusted enforcement, cumulative impact as a hypothesis, surgical containment, privacy-first/local deploy, and open-core/partner channel *still under discussion*.

### Adjacent compiler: what it would do

1. **Human-set outer limits:** explicit purpose, sponsoring identity, risk tier and hard organizational policy. *The agent cannot grant itself authority by writing a convincing task description.*
2. **Offline discovery:** source code, existing grants, OpenAPI, database schema, regression tests and approved traffic produce **candidate** operations, ownership links, field restrictions and business effects. Include source evidence and uncertainty; do not learn permissions by treating all historical behavior as safe.
3. **Independent verification:** check that every proposed field, action and ownership relation exists; test negative cases; require review of ambiguous/destructive actions. Policies are signed/versioned, reversible and revocable.
4. **Task-specific compilation:** emit typed MCP/HTTP tools, object-bound handles, expiry, step-up requirements and a machine-enforceable grant. Reuse existing policy infrastructure and native application controls.
5. **Source-point enforcement:** tool/backend/database must apply the contract, even if an agent discovers an alternate endpoint, obtains a broad token, or skips a gateway. A hidden tool is not a security boundary.
6. **Graph-aware control:** link authority/delegation and per-task cumulative totals across agents/gateways; suspend only the risky edge or require approval before a dangerous action. Treat observability gaps as unknown/high risk rather than claiming complete coverage.
7. **Evaluation:** legitimate task completion, prevented harm, false denials, integration hours and incident recovery—not number of generated tools or tokens wasted by attackers.

**Runtime design principle:** deterministic enforcement only. Models may propose rules and variants **offline**; rules pass objective validation and human review before production. No model must outsmart an attacker in the hot path.

### Visual conceptual flow

```text
  Business goals + human sponsor + enterprise risk envelope
                            |
     Existing systems: code + policies + tests + schema + traces
                            |
                  OFFLINE policy learner
                [candidates, not authority]
                            |
               Verifier + reviewer approval
                            |
                 Agent World Compiler
            [per-task contract, tools, grants]
                            |
            Existing IAM + enforcement points
                            |
  Real backends/resource controls: objects, fields, amounts, time
                            |
           Swarm Graph: lineage + delegation +
              cross-agent cumulative impact
                            |
            Surgical hold / approval / revocation
```

### What should remain unchanged in v0

Do not convert websites, rewrite business logic, invent protocols, build a new universal identity system, promise automatic remediation, or require full-stack access before a customer has a compelling paid use case. Preserve the existing plugin and shadow-mode path; start with one known workflow and controlled read-only discovery.

## 3. Where this could be different — and where it isn't

**Crowded already:** tool filtering; MCP gateways; agent registries; OAuth/workload identity; short-lived grants; task-bound permissions; object/row/field controls; semantic policy generation; policy repair; graph-based risk and cut-path visualizations. A generic "Agent World" UI is not a defensible security business.

| Published source (2026 status) | What it already does / claims | Required proof of incremental value |
|---|---|---|
| [Microsoft Agent 365 GA + October 2026 dynamic permissions](https://www.microsoft.com/en-us/security/blog/2026/10/19/agents-are-your-newest-insiders-security-must-move-at-their-speed/) | Agent control plane; task/time-scoped authority with human approval as described by Microsoft. | Cross-platform workflow constraints or legacy-app integration that a Microsoft-first team cannot simply configure. |
| [AWS TOLAP (Sept 2026)](https://aws.amazon.com/blogs/opensource/introducing-tolap-object-level-access-control-for-ai-agent-tools/) | Open-source tool-object access; source enforcement, purpose-binding, delegation, field/row filtering and action validation. | Who writes/maintains the *correct* business policies, how long it takes, and whether Swarm Graph can enforce cumulative cross-tool effects beyond available baselines. |
| [Descope Agentic Identity Hub 3.0](https://www.descope.com/blog/post/agentic-identity-hub-3) | Agent governance, policy and enforcement across gateways/MCP/APIs, workload identity and delegated access. | Demonstrable cross-vendor lineage and business-effect controls beyond identity and per-call policies. |
| [Oso agent least privilege](https://www.osohq.com/oso-for-coding-agents) | Agent permission narrowing and runtime audit/control are already commercial product themes. | Superior policy discovery, correctness and business-workflow outcomes; not simply "least privilege for agents." |
| [MCP tools spec (2026-07-28)](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/server/tools.mdx) | Tool visibility may vary with the presented authorization; object handles need independent authorization. | A generated tool list is a standards-compatible implementation choice, not proprietary security. |
| [Ote, OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/zhang-wen) | Extracts database access-control policies from Rails apps by exploring code paths. | Generality beyond narrow tech stacks and *ground-truth* authorization, without overgeneralizing observed behavior. |
| [Reparo preprint, Oct 30 2026](https://arxiv.org/abs/2610.41800) | Authors report LLM-aided policy synthesis, repair and validation on 228 repositories across Cedar/OpenFGA/Rego. | A direct novelty challenge to "automatically generate policies from source." Preprint results require independent comparison and do not prove business authorization correctness for our cases. |

**Potential, unproven wedge:** compile **the customer's undocumented business effects** into enforceable, *cross-agent* task contracts that preserve legitimate operations and make downstream bypass impossible, without a month of hand-coded policy. The hard part is **semantic correctness and deployment economics**, not code generation.

### Cross-repository evidence (do not import its success claims uncritically)

Earlier research in [barhoz10/moving-target-defense](https://github.com/barhoz10/moving-target-defense) explored `LEARN-AI` and data boundaries. [Issue #32](https://github.com/barhoz10/moving-target-defense/issues/32) reports: in two of three attempts on a previously unseen third application, ~77–78% coverage with seeded harms blocked but **15–20% legitimate denials**; later fixes reached ~85–86% coverage and **12.5% legitimate denials**, and one seeded harm was blocked accidentally. The first attempt failed. Those results are *engineering signals only*, not generalization evidence for the new repo.

## 4. Commercial hypotheses: two stories, one possible platform

| Option | What gets purchased | Likely champion / approver (hypothesis) | Proof needed | Failure mode |
|---|---|---|---|---|
| **A — current Swarm Graph** | A narrow path to approve multi-agent workflows: cross-agent lineage, early warnings, surgical containment and evidence | CISO + security/platform | Customer's incumbent missed a real chain; narrower intervention preserves work | Few real multi-agent networks, incumbents clone graphs |
| **B — Agent World Compiler** | Reduce hours of manually integrating secure permissions for an agent accessing legacy business systems | CTO / VP Eng / Head of AI Platform; CISO/AppSec veto | Measurably faster safe rollout versus existing tools; low false denials; no bypass | Policy inference inaccurate and incumbents already solve it |
| **C — combined safe-autonomy control plane** | A pre-authorized task contract plus live multi-agent cumulative-risk containment | Joint CTO/platform + CISO | Extra harmful outcomes prevented vs A and B separately, with tolerable friction | Hardest integration, unclear budget split and slow sales |
| **D — Generated Internet** | Developer/platform infrastructure for dynamically constructed capability surfaces, perhaps verified disposable execution | Buyer unknown | Independently proven cross-app/runtime benefits | No evidence A/B/C naturally expands to internet-scale adoption |

**Proposed order:** Keep selling/discovering A. Investigate B as a *bounded experiment*, allow C only if its incremental value is measurable, and retain D as vision. Do not blend "new internet" into the immediate CISO pitch.

**Alternative distribution hypothesis:** A free `agent-capability-diff` / CI report could show what a proposed workflow would be able to do under existing vs task-scoped grants, with deterministic test evidence. It could spread within engineering teams and hand a security-approved rollout to the budget holder. This is a candidate developer-led channel, **not** proof of B2C demand or network effects.

## 5. Security/economic pitfalls to falsify first

1. **Policy correctness / false denials.** Source, schemas and logs do not reveal the business's full intended policy; a learner can confidently encode insecure historical behavior. Human review and negative tests are essential.
2. **Bypassable gateway.** If agents can call original APIs, shell commands, apps or direct DB credentials, generated tools merely hide unsafe power.
3. **Semantic drift.** "Generated" must not mutate amounts, objects, account ownership, business state or delegated identity.
4. **Budget consistency.** Cumulative limits across concurrent agents/services require reliable shared state, idempotency, replay protection and clear failure behavior; a pretty graph isn't enforcement.
5. **Provenance vs causation.** Seeing untrusted content is not evidence an agent obeyed it. A false "poisoning" causal claim can paralyze normal workflows.
6. **Incumbent absorption.** Microsoft, AWS, Descope, Oso and security graph providers could integrate the same primitives; validate a narrow user-defined unmet need.
7. **Code and data access.** Buyers may not allow source access; a low-friction read-only/staging path must exist, otherwise even a correct compiler fails commercially.
8. **Multi-agent market timing.** The team may sell to a future workflow nobody runs now. Ask about actual current deployments, not enthusiasm.
9. **Moat discontinuity.** Code/stack regeneration has a much harder equivalence problem than task interface generation. Success with C does **not** prove D.
10. **Ownership of the deal.** CTO wants speed, CISO wants control, platform owns installation; if no single sponsor can approve purchase, a dual-benefit pitch loses deals.

## 6. Decision framing: bridge vs. story

**A real technology bridge exists only if:**
- A verified *authority/effect model* learned from current applications is reusable to enforce task-specific capabilities.
- That model enhances real **cross-agent** safety better than current per-call rules.
- The same model can subsequently specify and verify multiple interchangeable implementations of a component without introducing new security defects (a separate, much harder gate).

Otherwise, "Generated Internet" should remain research branding, not a product roadmap claim. The defensible company may simply be a strong safe-autonomy infrastructure company; that is an acceptable outcome.

**Working positioning to test, not publish externally yet:**
- Near term: **"Secure the swarm. Unlock autonomy."**
- Possible differentiator: **"Compile safe, task-bound capabilities from the systems you already run; enforce the limits across the entire agent workflow."**
- Distant thesis: **"From exposing applications to generating the minimum capabilities needed for every interaction."**

## Primary references and provenance

**Verified external sources, research cut 2026-11-07:** [Microsoft Agent 365 GA (May 2026)](https://www.microsoft.com/en-us/security/blog/2026/05/01/microsoft-agent-365-now-generally-available-expands-capabilities-and-integrations/); [Microsoft task-scoped permissions (Oct 2026)](https://www.microsoft.com/en-us/security/blog/2026/10/19/agents-are-your-newest-insiders-security-must-move-at-their-speed/); [AWS TOLAP (Sept 2026)](https://aws.amazon.com/blogs/opensource/introducing-tolap-object-level-access-control-for-ai-agent-tools/); [Descope (Oct 2026)](https://www.descope.com/blog/post/agentic-identity-hub-3); [Oso](https://www.osohq.com/oso-for-coding-agents); [MCP tools 2026-07-28](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/server/tools.mdx); [Ote, OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/zhang-wen); [Reparo preprint (Oct 2026)](https://arxiv.org/abs/2610.41800); [NSA MCP security design considerations (2026)](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4496698/nsa-releases-security-design-considerations-for-ai-driven-automation-leveraging/).

**Internal:** [strategy definition](strategy-definition.md), [market/threats](market-and-threats.md), [partner's safe-autonomy proposal](safe-autonomy-strategy.md), [product spec](product-spec.md), [existing PoC results](../poc_results/README.md), [external strategy review](../reviews/2026-11-07-external-review-safe-autonomy.md). Verify experiment claims against the source files before use in external communications.

**Review discipline:** No founder decisions changed. No code, production rules, customer data, or outreach modified. This proposal intentionally preserves the current five-interview / design-partner gate.
