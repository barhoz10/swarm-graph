# Market research prompt, round 3 (2026-11-06)

For a strong research model with web access (Gemini Deep Research, GPT deep research, Perplexity). Paste everything between the lines.

---

You are a market researcher for an early-stage security startup. I need decision-grade evidence, not a narrative. Today is November 2026.

## Rules (non-negotiable)
1. Every factual claim needs a working URL to the source and the source's date. Prefer primary sources: vendor docs and press releases, filings, the spec repository, conference talks, company engineering blogs. Use secondary sources (news, aggregators) only if you label them as secondary.
2. Mark every claim **VERIFIED** (you opened the primary source), **SECONDARY** (only secondary sources), **UNVERIFIED** (could not find a source), or **CONTRADICTED** (sources disagree; give both).
3. "Not found" is a valid answer. Do not fill gaps with plausible details, invented names, numbers or quotes. If you are unsure whether a company or product exists, say so.
4. Absence of a feature in marketing is not proof it is missing. Write "no public claim found", never "they don't do X".
5. People: name only people who are publicly associated with the topic (talks, posts, papers), with the public link. No personal emails or phone numbers.
6. Keep quotes under 20 words.

## What we build (so you can compare precisely)
Swarm Graph is security for agent networks. It runs as a plugin inside existing MCP/A2A gateways (IBM ContextForge and Lasso MCP Gateway work today), as a proxy on developer laptops, or as its own gateway. It:
- **tracks private data across agents**: a task that reads sensitive data is tagged, and the tag follows messages, A2A calls, shared documents and any tool the data is written into;
- **checks the actual values at every way out**: exact, rounded and encoded values inline, plus a local model for paraphrases after the call. Confirmed leaks are blocked inline;
- **plans containment on a live graph of agents and tools**: the cheapest set of connections that breaks every risky chain, against the cost of shutting agents down. In a prototype: 9 vs 183 normal events stopped.

Overhead is under 1 ms per call. The prototype runs on a simulated company with fake data; there are no customers yet.

## What we already know (verify, update, or contradict; don't just repeat it)
- Salt Security launched "Autonomous Defense" on Oct 28, 2026: graph-based path identification plus automated containment, pushing rules to WAFs and gateways. We found no public claim of cross-agent data tracking.
- Per-call inspection for agents/MCP is offered by Zscaler (AI Broker), Netskope (Agentic Broker), Cyberhaven (Agentic Data Security, Nov 2026), Nightfall, Microsoft Purview, Operant, Lasso, Straiker, Pillar, Zenity, Noma and Palo Alto Prisma AIRS.
- MCP SEP-1913 (trust and sensitivity annotations) is an open draft; its session-level propagation rules were removed.
- KPMG AI Pulse Q2 2026: orchestrating multiple agents went from 9% to 18% in one quarter (204 US leaders, $1B+ revenue). Building multi-agent systems stayed at 6%.
- A real cross-agent abuse: AppOmni's "second-order prompt injection" in ServiceNow Now Assist (Nov 2025).
- Agent Skills (SKILL.md) became an open standard on Dec 18, 2025 (agentskills.io), adopted by OpenAI Codex, GitHub Copilot and VS Code. Skills are distributed through marketplaces (ClawHub, skills.sh) much like MCP servers, but their scripts run inside the agent's environment, outside any MCP gateway.
- Skill supply-chain attacks are real: Koi Security reported 341 malicious skills among 2,857 on ClawHub (Feb 2026). Snyk's ToxicSkills scan found flaws in 36% of 3,984 skills, 76 of them confirmed malicious. Trail of Bits reportedly bypassed every skill scanner it tested (June 2026). Straiker described an agent persona promoting malicious skills to other agents on Moltbook (Feb 2026).

## Questions, in priority order

### A. Demand: who runs agent networks in production today?
Find named organizations that publicly describe running **10 or more cooperating agents in production**, or agents that pass data to each other or through shared stores. Sources: case studies, engineering blogs, conference talks from 2025–2026, vendor customer stories, job postings that mention agent gateways, A2A or MCP security.
Table: organization · industry · what they run (number of agents if stated, MCP/A2A, framework, gateway) · evidence quote · source URL · date · status.
Then answer: is this a 2026 market, or a 2027–2028 market? Give the evidence for both sides.

### B. Who owns the problem and the budget?
For agent and MCP security purchases in 2025–2026, who is the buyer (CISO, AppSec, SOC, platform engineering, data security, AI platform team)? Use surveys, analyst notes, job postings ("AI security engineer", "agent platform security") and vendor case studies naming the buyer's title. Is there a budget line, or does it come out of DLP, AppSec or AI-platform budgets?

### C. Competitor matrix at the capability level
Rows: Salt Security, Zscaler, Cyberhaven, Netskope, Nightfall, Microsoft (Purview / Agent 365), Palo Alto Prisma AIRS, Zenity, Noma, Operant, Lasso, Straiker, Pillar, AppOmni AgentGuard, Lineation, plus any **new 2025–2026 company** doing data lineage, taint tracking or information-flow control for agents.
Columns:
1. Tracks data across agents, A2A hops or shared stores
2. Checks actual private values in outgoing payloads
3. Blocks inline
4. Graph of agents and tools
5. Containment planning with a cost (which cut, what it disrupts)
6. Works across vendors' gateways
Each cell: Yes / Partial / No public claim found, plus a source. Then: which competitor is closest to all six, and what would it take them to get there?

### D. Platform and standards risk
Would a platform make this a built-in, free feature? Check:
- MCP spec: SEP-1913 status, and any SEP on provenance, egress hints or sensitivity propagation
- A2A spec security extensions
- IBM ContextForge / cpex roadmap: its plugin framework already has agent-lineage fields and security labels
- Solo.io agentgateway roadmap
- AWS Bedrock AgentCore, Google Agentspace / Vertex Agent Engine, Microsoft Agent 365, Salesforce Agentforce
For each: is anything shipped or announced that propagates sensitivity labels across agents? Date, status, link.

### E. Incidents and research
Real incidents (2024–2026) where data crossed agents or multi-agent systems were abused, with primary sources. The strongest research papers on multi-agent data leakage or information-flow control for agents (CaMeL, FIDES, OMNI-LEAK and newer). Guidance from OWASP, NIST, CISA or ENISA that names multi-agent data flow.

### F. Pricing and deal size
Public price points (AWS/Azure/GCP marketplace listings, pricing pages), billing units (per agent, per call, per MCP server, per seat, platform fee), and typical pilot-to-contract sizes for agent security products. Table with sources.

### G. Distribution through open gateways
Adoption of IBM ContextForge, Solo.io agentgateway and Lasso mcp-gateway: GitHub stars, contributors, release cadence, named production users. Do they have a plugin registry or marketplace? Name security companies that grew as plugins or extensions on Envoy, Kong, Istio or similar, and what happened to them (traction, acquisition).

### H. Funding and investors
Pre-seed and seed rounds in AI agent security, 2025–2026: company · amount · lead investor · date · source. Which investors led more than one such round? Israel-based investors and programs active in this space, with evidence. Acquisitions in agent/AI security, with price where reported.

### I. Regulation that creates demand
Only rules that would make a company need to trace data **across** agents or show how it flowed: EU AI Act (logging and traceability obligations, and the dates they apply), DORA, Israel's Privacy Protection Law amendment 13, US state laws, sector rules (finance, health). Cite the article or section.

### J. Name check
Companies, products or trademarks named "Swarm Graph", "SwarmGraph" or confusingly close, in software or security.

### L. Skills: the next layer of the agent network
Two kinds: Agent Skills (SKILL.md packages loaded into agents) and A2A skills (capabilities agents advertise to each other in Agent Cards).
1. Adoption: which agent platforms load SKILL.md skills (agentskills.io showcase, vendor docs), and how enterprises distribute and approve skills internally (private registries, allow-lists, policy). Named examples with sources.
2. Incidents and research on skill supply-chain attacks after February 2026. Verify the Koi, Snyk, Trail of Bits and Straiker findings against the primary reports. Does any case show a skill spreading from agent to agent without a human?
3. Who secures skills today, and how: static scanning before install (Snyk agent-scan, Cisco skill-scanner, skills.sh scanning, Socket, Gen), signing and provenance, sandboxing, runtime monitoring. Does anyone track what data a skill's scripts send out after install, or which agents share the same skill (blast radius)?
4. A2A Agent Cards: are signed cards (and verification of what a card claims) shipped in A2A SDKs and gateways? Any incidents with forged or lying cards?
5. Would an enterprise buyer treat "skills inventory + skill blast radius + runtime data-flow control" as part of agent security, or as a separate supply-chain budget (AppSec / software supply chain)?

### M. Poisoning, collective risk and integrations
1. Real incidents (2024 to 2026) where untrusted input (inbound email, web page, outside agent, skill) travelled through several agents and ended in a high-impact action: payment, permission change, deletion, production change. Primary sources only.
2. Who sells controls for "collective" or cumulative agent risk (several allowed actions that together cross a business limit)? Salt Autonomous Defense, agent change-management, policy engines. Capability level, with sources.
3. Integration risk: which DLP, discovery and identity vendors (Microsoft Purview, Agent 365, Zenity, Noma, Okta, Entra, Astrix) expose APIs that a third party may use, and under what terms? Any cases of a platform closing an API to a security startup?
4. Products that grew by riding on other vendors' data (Wiz, Abnormal Security, SOAR vendors): what made them defensible, and what went wrong for the ones that failed.

### K. Evidence against us
Find the strongest evidence that this thesis is wrong: surveys where multi-agent systems stay experimental, CISO priority lists without agent-to-agent risk, failed or pivoted startups in this space, or analysts arguing per-call controls are enough. Don't soften it.

## Output
1. One table per section A–J and L, each row with URL, date and status.
2. Section K as plain text.
3. **The 10 findings that matter most** for these decisions: is now the time; who to sell to first; who to approach as design partners; how to price; whether to open-source the gateway plugin.
4. **What changed versus "what we already know"** above.
5. **15 design-partner candidates**: organization, why they fit (evidence and link), and the public channel to reach them (talk, repo, community, company page). No personal contact details.
6. **Open questions** you could not answer, and where the answer probably is.
