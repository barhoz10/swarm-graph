# Market research, night of 2026-11-06

**Bottom line:** the inline MCP / agent gateway layer is already crowded and partly open source. Nobody we found documents chain tracking across agents, blast radius, or containment planning on a graph. Our product should be the analysis and containment layer that runs on top of existing gateways, not one more gateway.

Everything below comes from vendor pages, press and secondary reviews, not hands-on product tests. "Not documented" means we found no public claim, not that the feature is missing.

## Competitors we had not covered

| Company | What it does for agents | Money / status | Chain across agents, graph, containment |
| --- | --- | --- | --- |
| [Straiker](https://www.bankinfosecurity.net/straiker-raises-64m-to-safeguard-autonomous-ai-agents-a-32093) | Discover AI (agent visibility) and Defend AI (runtime detection, the company claims under 300 ms and over 98% accuracy). Gartner Representative Vendor, Guardian Agents | $64M Series A, June 2026, $85M total | Not documented. Tests multi-agent architectures before they ship |
| [Operant AI](https://rss.globenewswire.com/news-release/2026/05/04/3286769/0/en/operant-ai-launches-endpoint-protector-securing-shadow-ai-coding-agents-and-mcp-across-the-enterprise.html) | MCP Gateway (blocks prompt injection and inter-agent spoofing), Endpoint Protector (May 2026) for shadow AI and local MCP, per-tool access control | Not public | Not documented. Endpoint product covers the local-MCP blind spot |
| [Lasso Security](https://itbrief.co.uk/story/lasso-introduces-first-security-gateway-for-mcp-workflows) | Open-source MCP gateway, plugin-based (PII masking with Presidio, injection detection), self-hostable | Not checked | Not documented. **A second plugin host for us**, besides ContextForge |
| [Pillar Security](https://www.pillar.security/blog/pillar-security-named-as-a-2026-gartner-r-cool-vendor-in-ai-software-security) | AI asset inventory (agents, MCP tools), red teaming ("RedGraph"), runtime protection. Gartner Cool Vendor 2026. Tel Aviv | $9M seed, April 2025 | Graph used for offensive testing, not runtime containment |
| [Aim Security](https://www.helpnetsecurity.com/2025/09/04/cato-networks-aim-security/) | Acquired by Cato Networks (Sept 2025, reported ~$350M). AI firewall inside Cato SASE | Acquired | Not documented |
| [Protect AI](https://securityboulevard.com/2025/04/palo-alto-networks-to-acquire-protect-ai-launches-ai-security-platform/) | Acquired by Palo Alto Networks, folded into Prisma AIRS (posture, red teaming, runtime) | Acquired | Not documented |

**Pattern:** big security platforms buy AI security startups (Palo Alto buying Protect AI, Cato buying Aim, SentinelOne buying Prompt Security, Snyk buying Invariant Labs). An exit path exists. The flip side is that the platforms will cover the generic layer themselves.

## The two closest threats, one level deeper

| Vendor | What is documented | What is not |
| --- | --- | --- |
| [Zscaler AI Broker + AI Access Graph](https://futurumgroup.com/insights/zscaler-bets-on-agentic-ai-security-at-zenith-live-2026/) | "Enforcement layer for A2A and MCP traffic", Agent Registry with fine-grained access. Access Graph (from the Symmetry Systems acquisition) maps identities, apps and data sources | Multi-hop tracking, lineage across chained agent calls, blast radius, containment. No GA dates |
| [Cyberhaven, Spring 2026 and Agentic Data Security](https://www.cyberhaven.com/product-launch/spring-2026) | Lineage "across every action and workflow", agent visibility, real-time guardrails | Agent to agent, a file written by one agent and read by another, MCP gateway or A2A coverage |

The open questions from the thesis doc stay open. Only a demo of each product can answer them.

## Pricing

- **No vendor publishes a per-agent price.** [One survey](https://accuroai.co/blog/what-ai-security-actually-costs) says vendors have not agreed on the billable unit.
- **Noma** lists its platform at **$200,000 for 12 months** on AWS Marketplace ([review](https://appsecsanta.com/noma-security)), without saying how many units that covers.
- Zenity's marketplace listing is a placeholder, and real pricing goes through a quote.
- **For us:** the market is priced as an enterprise platform ($100K+ per year). A plugin on an open gateway could start with a smaller unit, such as per protected agent network or per gateway, and grow from there. This is a hypothesis to test in conversations, not a decision.

## Demand: who runs multi-agent systems in production

- **A2A:** the Linux Foundation reported [150+ supporting organizations](https://linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year) in April 2026, with production use in supply chain, finance, insurance and IT operations. **It does not name the production customers.** Supporters are not deployments.
- **Named public cases are rare.** The best one found: [a multi-agent security-operations system in a Tier-1 telco's 5G core](https://www.infoq.com/articles/multi-agent-security-operations/) (A2A plus MCP, 40% faster detect-and-respond). A practitioner report describes [14 agents in production](https://www.thestackstories.com/blog/agentic-ai-in-production-2026-lessons).
- **Meaning:** large multi-agent networks in production are still rare and mostly not public. That supports the plan's order: design partners are teams building multi-agent platforms now (platform engineering, internal AI platforms, SOC automation, insurers, telcos), not CISOs of companies with hundreds of agents.

## Design-partner profiles (where to look, nothing sent)

1. **Internal AI platform teams** at companies that already run 10+ agents on A2A or MCP. Find them in A2A and AAIF community calls, Linux Foundation member lists, and the authors of production write-ups like the InfoQ telco article.
2. **Teams running ContextForge, agentgateway or Lasso gateway.** They already have the gateway. Our plugin is a one-line add-on. Find them in the projects' GitHub discussions and issues.
3. **SOC automation teams.** Agent chains are their daily work, and "blast radius plus a surgical cut" is their language.
4. **Regulated industries** (insurance, banking, telco): data lineage is a compliance requirement.

## What this changes

1. **Confirmed: don't build a gateway business.** Operant, Lasso, Zscaler, Netskope and Nightfall all ship MCP gateways, and Lasso's is open source. Ship the analysis engine as a plugin for ContextForge and Lasso first, agentgateway later.
2. **The bypass objection has an answer in the market.** Operant sells an endpoint product for local MCP. Our local proxy mode is the light version of that, and it feeds the same graph.
3. **The pitch line holds:** "Gateways see each call. We see the chain, and cut it surgically." No source found contradicts it.
