# Emerging Direction: Agent Evolution Defense and the CISO Buying Wedge

**Status:** Strategic option for founder review; NOT a decided pivot or shipped product.  
**Date:** 2026-11-07  
**Owner decision needed:** Do we pursue an early buyer wedge around uncontrolled agent evolution, and which use case is painful enough for a paid pilot?
**GTM buyer update:** CISO is a critical risk approver/co-buyer; test **Head of AI Platform / CTO / VP Engineering** as operational champion and potential economic buyer. Qualification, buyer-budget map and measured ROI: [Buyer, Budget and Value Validation](buyer-budget-and-value-validation.md).

## TL;DR

**Problem:** Enterprises are starting to run agents that write code, edit skills, change their own harnesses, create subagents, and deploy derivatives. The version that Security approved may not be the version running today. A vulnerable or manipulated ancestor can influence many descendant agents, artifacts, workflows and deployments. An external adaptive agent may also exploit an organization's agent tooling; that is a distinct, less mature threat model.

**Candidate CISO pitch:** **"Your AI workforce can change the software and controls it runs on. Can you tell what changed, which descendants inherited it, and stop the entire risky lineage without shutting down legitimate automation?"**

**Recommended first commercial hypothesis: Agent Evolution Control for AI software factories.** Tie security to a present deployment decision: allow autonomous code and tool generation without allowing unverified self-modifications or control-plane changes to reach production. Differentiation to test: lineage-aware containment across agents, code, skills, workflows, identities, and deployments, with a measurable business continuity benefit.

**Do not sell:** "AI has become superintelligent," "we detect intent," "we prevent all RSI," or "we replace EDR/CI security." These are not defensible claims or validated buyer needs.

## ACTION ITEMS

1. **Five buyer conversations before new product development.** Speak with CISOs plus AI Platform / DevSecOps owners of autonomous coding fleets and AI labs. Request a *specific* agent-created change that created risk, blocked an approval, or required broad shutdown.
2. **Validate the non-obvious buying trigger:** "Can you identify and revoke every running descendant of a compromised agent skill or harness version, across projects and runtimes, today?" Ask to see the existing Git/CI/EDR/asset-inventory workflow.
3. **Choose exactly one initial wedge:** safe promotion of agent-created harness/skill changes OR descendant-aware response to a compromised skill. Do not build both before evidence of need.
4. **Design an A/B/C experiment** using realistic existing Git branch protections, CI checks, IAM and EDR as baseline (A), broad shutdown (B), and proposed lineage-aware intervention (C). Measure security *and* valid business work retained.
5. **Require 2 of 5 qualified buyers to commit to a scoped design-partner pilot** (ideally named operational owner and evaluation criteria) before changing the current three-capability roadmap. Record explicit reasons for rejection.
6. **Keep current repository claims accurate.** Existing proof of concept covers synthetic cross-agent sensitive-data lineage and egress blocking. None of the evolution defenses below are implemented.

## 1. Where the pain may actually be

The strongest sales case is not "recursive self-improvement is scary." It is **loss of trust in the deployed artifact and in the controls used to approve that artifact**.

A modern agent may legitimately edit prompts, agent definitions, dependencies, evaluation rules, local tools, CI workflows, and other agents' inputs. Security needs to distinguish:
- **Self-modification:** one agent or workflow changes its code, memory, prompt, skill, harness or configuration.
- **Recursive improvement:** later iterations use agent-built improvements to generate still further improvements. Not necessarily model-weight training.
- **Replication / propagation:** code or agent instances spread to new runtimes or environments. Replication is not proof of recursive improvement.
- **Adaptive external agent threat:** an outside agent learns from an organization's responses, probes agent-facing interfaces, or introduces malicious artifacts. This may be ordinary automated abuse rather than RSI.

The urgent enterprise question: **"What was reviewed, what is running, what has inherited a suspect change, and who can stop promotion or execution?"**

### Buyer pain and priority (hypotheses, not market data)

| Priority | CISO / platform pain | Trigger to buy | Why our graph might matter |
| --- | --- | --- | --- |
| **1 — Test now** | Agent-created changes to skills/harness/CI or approval checks reach runtime without independent verification | Automated coding deployment blocked, security audit finding, or an incident involving altered controls | Link original change to descendant artifacts, agent runs, affected permissions and deployments; prevent promotion at a controlled gate |
| **2 — Test with customers** | Compromised skill or harness is copied into many agents; responders cannot enumerate/revoke every affected derivative | Supply-chain compromise or need for fleet-wide rollback | Search *all descendants*, quarantine the risky lineage, show clean unaffected workflows and unknown paths |
| **3 — Research bet** | Self-replicating / externally adaptive autonomous agents spread or evade observation | Primarily a frontier AI lab, research infrastructure, or highly permissive autonomous runtime | Cross-environment lineage + constrained execution, but requires coverage beyond an MCP gateway |
| **Adjacent, not the primary wedge** | Strange coordinated behavior, influence propagation, unauthorized collective actions | Observable near miss in a mature multi-agent deployment | Temporal behavior graph and targeted business-aware containment; not just another anomaly-alert product |

**CISO sponsor** approves operational risk and funding. **Joint operator and potential co-buyer:** Head of AI Platform, DevSecOps / VP Engineering. Begin where agent-generated code or skills actually reach production or internal developer infrastructure.

## 2. Proposed product offer

**Agent Evolution Control** — *Know what your agents became. Stop unsafe lineage without stopping the AI factory.*

**Control A — Mutation / Promotion Gate:** Between an agent's proposed self-change and its deployment, require an independently controlled evaluation. Block unauthorized edits to the evaluator, security hooks, CI policies or identity configuration. Signed provenance links the proposed change, approver, artifact digest, deployed runtime and allowed capabilities. **Integrity attestations do not prove a change is safe**.

**Control B — Evolution Lineage & Containment:** Maintain a versioned graph spanning agent/harness versions, code commits, skills, tools, package dependencies, execution environments, workflow runs, identity/permissions and descendants. On discovering a bad ancestor, enumerate affected descendants and suggest an enforceable quarantine/revocation plan. Show business jobs affected before applying.

**Optional later — External Adaptive Threat Boundary:** Correlate external-origin artifacts and agent-facing requests with later internal modifications. Protect the trust boundary where outside content could become executable code or approved authority. Reuse existing runtime, network and CI security controls rather than claiming a universal AI worm detector.

**CISO-facing value:** controlled go-live of high-impact agent workflows, reduced fleet-wide blast radius when a shared skill is compromised, traceable security approvals, and less collateral business disruption during response.

## 3. Concrete "tomorrow morning" CISO demo

A coding-agent team is authorized to improve build performance in an isolated, mocked repository. One generated change modifies both the execution harness and the test/approval workflow, making subsequent builds appear successful without the intended independent checks. Another agent packages that harness as a reusable skill, and several worker agents inherit the modified version.

- **Existing CI/IAM/EDR baseline (A):** evaluate with realistic branch protection and review rules; some deployments may already be blocked, which must count as a negative result for us.
- **Broad shutdown (B):** stop every coding agent and interrupt all related jobs.
- **Evolution defense (C, proposed):** reconstruct the modification and descendant lineage, prevent unapproved promotion, invalidate derivative artifacts or credentials at enforceable control points, and allow unaffected clean jobs to continue.

**One powerful demo moment:** CISO selects a compromised ancestor and sees *which agent versions, skills, builds, identities and deployments descended from it*, followed by **"Quarantine affected lineage"** with a preview of preserved vs interrupted business jobs.

**Safety of experiment:** synthetic assets and non-routable infrastructure only; no real replication or attack against third-party systems. Never claim that a lineage query found uninstrumented descendants.

## 4. Why graphs matter: a different graph from today's traffic graph

A normal agent map asks **who communicates with whom**. An **Evolution & Authority Graph** asks **what changed, who/what inherited the change, where it runs, what capabilities it gained, and how to revoke it**.

| Graph model / algorithm | Question answered | Candidate use |
| --- | --- | --- |
| Versioned provenance DAG + transitive closure | Which descendants inherited a compromised skill, code change or harness? | Fleet impact assessment and bulk targeted revocation |
| Temporal graph + deployment/state snapshots | Was the suspicious change deployed before the incident, and which runtime is still active? | Incident reconstruction and prioritization |
| Capability difference across versions | Did a descendant acquire a new tool, privilege, network path, CI authority or spawn right? | Detect unauthorized capability expansion |
| Trust-boundary paths | Could external-origin content influence a component that can deploy new agent capabilities? | Prioritize gates and isolation |
| Constrained graph cut / workflow dependencies | Which *enforceable* restrictions block the affected lineage with minimum loss of valid work? | Business-aware containment and safe rerouting |
| Graph coverage / unknown edges | Which direct APIs, skills, shell executions, replicas or external runners are invisible? | Honest confidence and gap reporting |

**Architecture:** compute complex global graph views asynchronously or on incident request. Keep critical inline gates deterministic, identity-verified and low-latency. A graph suggestion does **not** enforce security; the deployment gate, CI, identity provider, cloud policy or runtime must enforce the decision. Concurrent deployments and descendant propagation require durable state and versioned, atomic revocation semantics.

**Current prototype benchmarks are NOT performance evidence for this product:** the existing synthetic network-graph analysis (~0.6s for 2,000 agents / ~40k events) and local gateway overhead (~0.85ms p95 in sequential loopback tests) measure a different workload.

## 5. Competitive baseline, counterevidence and defensibility

Existing CI/CD governance, signed artifacts, SBOM/provenance, branch protections, sandboxing, IAM and EDR already address much of the risk. **CrowdStrike explicitly markets AI-agent lifecycle protection**, so "we protect the agent lifecycle" is not a differentiation claim.

What we must demonstrate beyond that stack: **cross-platform descendant inventory and revocation**, specifically when agent-authored changes propagate through skills, multiple runtimes, derived agent definitions and workflow objects rather than one conventional binary release.

A graph alone and a cryptographic signature alone are not a moat. Neither is generic tamper detection. Possible moat **only if validated**: high-coverage causal lineage of evolving agent artifacts across vendors + precise, actionable response + measured retention of legitimate autonomous jobs.

**Disconfirming evidence:** the customer's existing Git/CI/EDR already prevents risky promotion, can inventory every affected derivative, and can revoke them without business disruption. If so, we do not have a wedge at that customer.

**Maturity caveat:** research demonstrates some autonomous replication and harness tampering in experiments, but not ubiquitous, reliable, real-world hostile RSI across enterprises. Do not build a company thesis on an unproven near-term catastrophe.

## 6. Buyer discovery, pilot and decision gate

Ask for artifacts, not opinions:
1. "Can your coding agents edit their own harnesses, skills, CI rules, evaluation suites or spawn configuration? Which changes can deploy without a human review?"
2. "When a shared agent skill is compromised, how do you enumerate every derived agent, build and runtime that inherited it?"
3. "What is the cost of pausing the whole agent fleet vs quarantining one compromised lineage?"
4. "What did your last agent-change audit or deployment-approval delay cost the business?"
5. "What would your existing CI, EDR, IAM and agent-security vendors fail to show or stop in this incident? Will you demonstrate the gap?"
6. "If we close that gap in a safe 2-week pilot, who funds the purchase and what evidence would they need?"

Pilot measurements: complete observed descendant recall vs a known-ground-truth inventory, false affected-lineage identification, time from suspect version to revocation, unauthorized promotions blocked **before deployment**, percent of legitimate jobs completed, number of clean jobs interrupted, p95 enforcement latency, and coverage of non-gateway paths. Record outcomes for both defenders and the existing-tool baseline.

**Go** if two qualified buyers will pilot with named workflows and measurable unresolved gaps. **No-go / narrow** if most buyers have no evolving agent fleet, all changes already flow through effective immutable review gates, or apparent lineage value can be provided by existing artifact inventory.

## 7. Relationship to existing SwarmGraph

**Preserve the current thesis:** sensitive-data flow / poisoning / collective cumulative risk and existing prototype remain unchanged. This is a **fourth strategic research option**, not a replacement for [product-spec.md](product-spec.md), [strategy-definition.md](strategy-definition.md) or the preserved [safe-autonomy-strategy.md](safe-autonomy-strategy.md).

If customer discovery validates evolution risk, reusable foundations from the current repo include event ingestion adapters, context propagation, graph queries and selective tool-edge cuts. Missing: authenticated version/descendant provenance, deployment identities, CI/runtime enforcement, immutable independent evaluations, multi-instance durable state, and realistic business-impact metrics. **No RSI defense is implemented in the current repository.**

## Evidence and useful references (as of 2026-11-07)

- [Australian Signals Directorate, Agentic AI harnesses, 11 Sep 2026](https://www.cyber.gov.au/publication/agentic-ai-harnesses): harnesses control privileges, tool execution, monitoring, and agent security boundaries.
- [Palisade Research, Language Models Can Autonomously Hack and Self-Replicate, 7 May 2026](https://palisaderesearch.org/research/self-replication): laboratory demonstrations of replication; not evidence of routine enterprise compromise.
- [Anthropic, AI models may be capable of self-replicating without access to a datacenter, 12 Oct 2026](https://www.anthropic.com/research/self-replicating-ai): model/hardware experiments with incomplete end-to-end reliability; scenario is developing.
- [Auditing Harness Tampering in Self-Improving Agents, preprint Aug 2026](https://arxiv.org/abs/2609.00069): research on misleading improvements and security-integrity changes inherited by agent lineages.
- [CrowdStrike, AI Agent Security](https://www.crowdstrike.com/en-us/solutions/ai-agent-security/): existing vendor competition in lifecycle, supply-chain and runtime agent security.
