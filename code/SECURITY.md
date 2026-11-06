# Threat model and known gaps

swarm-graph is a prototype. This page says what it protects against, how it can be bypassed, and what is planned. A design partner should read this before a pilot.

## What it protects

Private data that a task read from a sensitive tool, then sent out (web, outside email, payment) by the same agent or by another agent the task reached through messages, A2A calls or shared documents.

## How it decides

| Layer | Catches | Cost |
| --- | --- | --- |
| Taint labels | Any egress from a task that touched private data: "possible" | Inline, under 1 ms |
| Value matching | The private values themselves: exact, rounded (within 3%), URL-encoded, base64, hex, spaced digits, reversed. Graded "confirmed" and blocked in enforce mode | Inline, about 0.1 ms on a 2 KB payload |
| Paraphrase review | Reworded facts ("just under two million", "about one million forty five thousand"): "likely" | Local model, 3 to 6 s, after the call, never blocks |
| Containment | The cheapest set of edges that breaks every risky chain seen (minimum cut), with its cost in normal traffic | Off the hot path, 0.6 s at 2,000 agents |

## Known ways around it

| Gap | Effect | Status / plan |
| --- | --- | --- |
| **Agents that bypass the gateway** (direct API calls, unproxied local MCP servers) | Unseen | The local proxy covers stdio servers a client is set up to launch through it. Plan: endpoint discovery of unproxied MCP servers, like Operant's endpoint product |
| **Task context not propagated** (an agent doesn't forward `x-swarm-ctx`) | Hops between requests look like separate tasks; chains inside one request are still caught | The ContextForge plugin stamps the header on A2A hops it sees. Plan: W3C baggage |
| **Splitting a value across calls** ("1,8" then "40,000") | Each part alone looks clean | Caught on the part that completes it: the engine checks each task's last 8 egress payloads joined in order (values of 6+ digits or characters). Earlier parts have already left. Splits over more calls, or across different tasks, are missed |
| **Heavier encodings** (encryption, compression, custom ciphers, steganography) | Value matching misses them | Out of scope for value matching. Partial answer: taint still raises "possible"; the paraphrase model sees only text |
| **Paraphrase the model misses, or over-reports** | "likely" can be wrong both ways | Never blocks on the model alone. Plan: measured precision and recall on a labelled set |
| **Non-text egress** (files, images, tool arguments built from many small pieces) | Only text payloads are matched | Plan: file attachments through the same views |
| **Derived data** (a ratio computed from salaries, a summary that names no value) | Not matched; "possible" only | By design: taint marks it, a human reviews |
| **Over-tainting** (a task touches one private record, then does lots of normal web work) | Many "possible" alerts | Value matching keeps "confirmed" precise. Company names are alert-only by default. Plan: taint decay and more per-field policy |
| **Sticky document taint** | A shared doc stays tainted after a clean task overwrites it | Deliberate (conservative): it can add "possible" alerts but never hides a leak. Plan: re-taint on overwrite when the new content holds no private values |
| **Misclassified tools** (a new tool that posts outside, not marked egress) | Unseen | `swarm_graph/classify.py` suggests classes from tool names and descriptions: 20 of 21 of our tools right, 0 missed, 1 over-flagged. The descriptions were written by us, so third-party servers will be harder; a person confirms |
| **The gateway itself** | A compromised gateway sees everything | Standard hardening; the prototype binds to 127.0.0.1 only |

## Fixed during the night of 2026-11-06

- **Recipient bypass.** A mail call counted as internal when the `to` string *ended* with the company domain, so `"x@evil.com, ceo@acme.example"` went out unchecked. Now every address in to, cc and bcc is parsed, and a call is internal only if all of them are. The owner rule needs a single outside recipient. Fixed in the gateway, the local proxy and both plugins; smoke tests it.
- **Laundering through a tool that isn't a document.** Only shared docs carried taint, so a value written into a CRM field and read back by another agent arrived as "possible". Now any non-egress call whose arguments hold the task's private values attaches exactly those values to that server, and later readers inherit them. Server-level, so coarse; but only the written values travel, so a block still needs those exact values to go out. Smoke tests it.
- **Full review (2026-11-06, later):**
    - A made-up task id dropped taint. There is now a per-agent floor of recently held values (`SWARM_AGENT_TAINT_SECS`), and reusing a task id merges taint.
    - Plain numbers within 3% gave false blocks ("T-1210" against MRR 1200), and the reversed view did too. Plain digits now match exactly; the tolerance applies only to rounded forms.
    - Units glued to numbers were missed ("1840000usd").
    - The minimum cut skipped a server that is both a source and an exit.
    - The paraphrase reviewer was prompt-injectable. Steering text is now caught by a rule, and the payload is delimited.
    - The ContextForge `x-swarm-agent` header overrode the authenticated user. It is now trusted only with `trust_agent_header`.
    - Latency was understated: a new MCP session on every call, and `gw_ms` left it out. Sessions are pooled, and `./run.sh bench` measures end to end.
- **Redaction gaps.** Blocked-event paths (edge cut, server not allowed, peer not allowed) and the paraphrase model's explanation logged raw values. Found with a redacted LLM run; all are scrubbed now, and smoke checks it.

## What the prototype itself exposes

- **The event log can hold payloads.** By default `data/events.db` stores tool arguments, including private values in blocked emails, which makes it as sensitive as the data it protects. With `SWARM_REDACT=1` (gateway) or `redact: true` (ContextForge plugin), every private value the task holds is masked as `[label.field]` in logged arguments, messages and destinations, and alerts record field names only. The fingerprints themselves stay in memory. Off by default so the demo can show what was caught. A deployment should turn it on.
- **Control endpoints have no authentication** (`/cut`, `/observe`, `/inject`). They are bound to 127.0.0.1. A deployment needs auth on all of them.
- **State is in memory, per process.** A restart forgets which tasks were tainted. Several gateway replicas need a shared store.
- **The local proxy fails closed for egress** when the gateway is unreachable, and open for other calls. `SWARM_FAIL_OPEN=1` changes that.

## Reporting

This is a private prototype. Report issues to the repository owner.
