# Swarm Graph: Deterministic Control + Generative Defense

> **Status:** Working product thesis / proposed expansion, **not a founder-approved decision or shipped feature**.  
> **Date:** 2026-11-07  
> **Scope:** Cross-agent communication, business-aware collective risk, RSI/drift, and response. Read alongside [product-spec.md](product-spec.md) and [safe-autonomy-strategy.md](safe-autonomy-strategy.md).

## TL;DR

- **Why now:** Enterprise agents increasingly collaborate across MCP, A2A, skills, shared memory, and business systems. A small deviation in one agent can propagate through an entire multi-agent workflow. **Recursive Self-Improvement (RSI)** is a *forward-looking risk scenario*: agents that can modify capabilities, prompts, tools, or other agents may accelerate this drift. Do **not** assume strong autonomous RSI is common in production today.
- **Problem:** Enable many heterogeneous, potentially conflicting AI agents to communicate and complete business work **safely as a system**, not merely pass per-agent or per-tool checks.
- **Idea:** Join **Business × AI × Security** context in **one temporal swarm graph**. Every relevant edge carries **sensitivity tags, trust level, value fingerprints, and cumulative action cost**, plus provenance and policy ownership.
- **Value:** **More autonomous business tasks completed safely at the same acceptable risk level.** Understand sensitive systems and agent dependencies at scale, protect the *forest rather than individual trees*, and reduce blast radius.
- **Response:** Deterministic controls are **PAUSE, DISPOSE, ISOLATE, SANITIZE**. **Generative Defense** proposes tailored defenses and test scenarios *outside the request path*; validated policy determines what may execute.
- **Adoption:** Start in **monitor-only / shadow mode** on existing gateways and telemetry. Do not modify data, block agents, or affect workflows until a customer explicitly enables a tested control.

## Action Items

1. Interview **five** CISOs / AI-platform owners with a named multi-agent workflow and measurable business impact. Validate whether cross-agent drift or collective harm is blocking production approval.
2. Pick **one** controlled scenario: untrusted ticket or skill update -> shared memory -> multiple agents -> cumulative risky production change. Include an optional **RSI-like capability drift** event (tool/skill/policy change), labeled as a hypothesis, not an observed customer trend.
3. Prototype the narrowest reversible control first. Compare **A: existing per-tool controls**, **B: full swarm shutdown**, **C: Swarm Graph surgical control**; measure unsafe actions prevented, legitimate tasks preserved, p95 latency, false interventions, and rollback.
4. Before promising **SANITIZE** or **DISPOSE**, identify a real enforcement hook for each message path, specify allowed transformations / disposal scope, audit and consent, and demonstrate that bypass paths are visible.
5. Evaluate Generative Defense only in **offline / sandboxed** experiments: AI may propose new tests or policy candidates; deterministic validation and explicit approval gate activation.

## 1. Why the risk becomes systemic

A typical enterprise will have agents performing different jobs, pursuing different operational objectives, sharing memories and tools, and delegating actions. Each agent can individually be authorized yet the **combined sequence** can cause a leak, privilege escalation, harmful configuration drift, or unacceptable cumulative business impact.

Three amplifiers matter:

- **Scale and coordination:** more nodes, delegation paths, shared resources, and inter-agent messages.
- **Context gaps:** business intent, model/tool behavior, and security signals are held in different systems.
- **Capability drift / RSI scenario:** if agent tools, skills, prompts, or policies can evolve, previously verified assumptions may expire; a modest change may propagate. This is a scenario to test, not a claim of demonstrated real-world RSI prevalence.

The target is **safe communication and action across the swarm**. Protecting one call, one model, or one agent is necessary but insufficient.

## 2. One graph, three kinds of context

| Lens | Answers | Example signals |
| --- | --- | --- |
| **Business** | What goal is being pursued and what is the consequence? | Workflow purpose, system criticality, approver, transaction value, cumulative budget |
| **AI** | Which agents, tools, skills, memory and delegated capabilities are involved? | Registries, Company Brain, MCP/A2A logs, tool/skill versions, handoffs, observed drift |
| **Security** | What is trusted, sensitive, allowed, and enforceable? | DLP labels, identity and grants, provenance, exposure vs adoption, gateway coverage |

**Sensor layer:** read agent/workflow activity; inventory registries, Company Brain, MCP servers and skills; ingest identity, DLP, business API and service metadata; use **existing** customer systems rather than replacing them.

**Graph layer:** record agents, workflows, tools, documents, systems, and time-ordered interactions. Each pertinent directed edge carries:

- `sensitivity_tags`: data and system classification inherited from customer policy.
- `trust_level`: origin and provenance, distinguishing **observed exposure** from **evidence of adoption**.
- `value_fingerprints`: privacy-preserving evidence that a known sensitive value moved.
- `cumulative_action_cost`: relevant aggregated money, privileges, configuration impact, or workflow risk against policy.

Not every observation proves malicious intent. Distinguish **confirmed**, **likely**, and **possible** findings.

**Analysis layer:** identify risky paths, communities, influence propagation, concentration/hubs, transitive permissions, and cumulative cross-agent impact. Use deterministic logic for enforceable high-confidence decisions. LLM-based analysis can support *offline* explanation and hypotheses, but must not become the trusted live authorization decision.

## 3. Deterministic response: four precise verbs

| Control | Exact meaning | Scope / safety gate |
| --- | --- | --- |
| **PAUSE** | Hold a specific action, message or workflow step before execution, pending policy, approval, or timeout. | Preserve the task and idempotency; define timeout and explicit fail-open/fail-closed behavior per risk tier. |
| **DISPOSE** | Terminate or revoke a **specific disposable execution context** (session, ephemeral agent instance, task sandbox, leased capability). | Never imply erasing business records or deleting an entire agent organization; persist evidence, provide controlled restart and scope checks. |
| **ISOLATE** | Temporarily cut selected **agent-to-agent / agent-to-tool edges**, revoke a narrowly scoped capability, or quarantine one skill. | Prefer minimum-cost edge cuts over fleet-wide shutdown; use TTL, rollback, and an auditable reason. |
| **SANITIZE** | Apply **explicit, policy-approved transformations** to inter-agent payloads: redact secrets, omit prohibited fields, validate typed inputs, or strip untrusted instructions before downstream consumption. | Preserve provenance and material business meaning; signal transformed content to the recipient; do not silently rewrite signed messages, payment details, permissions, or critical instructions. If safe transformation cannot be established, PAUSE or ISOLATE instead. |

All controls are **enforced only at trusted choke points with proven coverage**. Graph visibility without a hook to the action does not stop harm. Always log the initiating policy, affected edges, transformed fields (not raw secrets), result, expiry, and rollback.

**Response priority:** monitor -> annotate/alert -> PAUSE or SANITIZE on the narrowest eligible message -> ISOLATE a dangerous edge -> DISPOSE a clearly bounded disposable context only when necessary. This is a *design preference*, not a blanket severity-to-action rule.

## 4. Generative Defense: adaptation without trusting an online model

Generative Defense complements deterministic control; it does **not** replace it.

1. **Observe:** The swarm graph detects a changed tool, new trust path, unusual community, or business-risk escalation.
2. **Propose offline:** A model or policy synthesizer generates candidate segmentation, response rules, sandboxed scans, new test cases, or verified defensive configurations.
3. **Verify:** Typed policy checks, permission/ownership invariants, replay against legitimate workflows, safety limits, and (when required) human review.
4. **Activate conservatively:** Deploy only verified, scoped, reversible configurations through existing gateways / infrastructure, with versioning and rollback.
5. **Measure:** Did the change lower harmful outcomes **without** needlessly stopping legitimate autonomous work?

**Do not pitch:** automatic live rewriting of arbitrary inter-agent messages, self-modifying production defenses, guaranteed control over unseen pathways, or that an LLM can reliably judge harm in the hot path.

## 5. Product adoption and evidence status

- **Now in prototype (per current repo):** Local synthetic-company leak-chain detection, inline blocking of confirmed leaks, graph analysis and selective edge cuts; gateway integrations. These are **lab results with fake data**, not customer-production outcomes.
- **Specified / not yet proven:** Cross-agent poisoning and cumulative business-risk enforcement, comprehensive business context, RSI drift monitoring, PAUSE workflow approval, controlled DISPOSE, rich SANITIZE semantics, and generated defenses.
- **Land motion:** Connect via existing gateway / logs in **monitor-only** mode. Show cross-agent paths, sensitive systems, possible blast radius, uncovered enforcement paths and proposed least-disruptive controls. Turn on response only after a narrow, customer-approved test.

**North-star metric:** number / share of **autonomous business tasks completed safely** at an agreed risk threshold. Always pair with measured incident prevention, legitimate-work interruption, false positives, time to contain, integration coverage, and operational cost.

## 6. Five-slide storyline (content only)

1. **Why now?** More agents collaborate; small drift — and potentially future RSI — can cascade through a swarm.
2. **The problem.** Agents may be individually authorized yet collectively unsafe. Organizations need safe multi-agent communication and action.
3. **The idea.** Business × AI × Security, interpreted on one live, evidence-aware swarm graph.
4. **The value.** More autonomous tasks safely completed; map systemic risk, protect the forest, reduce blast radius.
5. **The product.** Sensors -> graph / business-risk analysis -> deterministic **PAUSE / DISPOSE / ISOLATE / SANITIZE** + offline **Generative Defense**, starting with non-invasive monitoring.

## Decisions to validate (not [Decided])

- Is the buyer's urgent pain **collective business-risk control** or primarily **cross-agent leak-chain tracing**?
- Can every proposed response operate through existing gateway/control APIs without intrusive application changes?
- Is customer-approved semantic SANITIZE safe enough, or should the first version be strict allowlist/redaction + PAUSE?
- Does Generative Defense provide a measured benefit over well-designed static policy for a defined scenario?
- Are real organizations exposing material RSI-like drift, or is this only a longer-horizon threat model?
