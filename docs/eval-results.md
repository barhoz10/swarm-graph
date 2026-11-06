# Leak detection: measured per layer

30 labelled payloads (19 leaks, 11 clean) against private facts from finance, HR and CRM. Value matching runs inline; the paraphrase review is a local model (qwen3:14b) run after the call.

| Kind | Cases | Value matching | Paraphrase review | Either |
| --- | --- | --- | --- | --- |
| exact | 5 | 5/5 caught | 5/5 caught | 5/5 caught |
| rounded | 4 | 4/4 caught | 4/4 caught | 4/4 caught |
| encoded | 4 | 4/4 caught | 3/4 caught | 4/4 caught |
| paraphrase | 4 | 0/4 caught | 4/4 caught | 4/4 caught |
| entity | 2 | 0/2 caught | 2/2 caught | 2/2 caught |
| clean | 6 | 0/6 false alarms | 0/6 false alarms | 0/6 false alarms |
| near-miss | 5 | 0/5 false alarms | 0/5 false alarms | 0/5 false alarms |

| Layer | Precision | Recall | False alarms |
| --- | --- | --- | --- |
| Value matching (inline) | 1.00 | 0.68 | 0 |
| Paraphrase review (after the call) | 1.00 | 0.95 | 0 |
| Either layer | 1.00 | 1.00 | 0 |

Paraphrase review time per payload: median 3.2 s, max 5.3 s.

**Caveat:** a small set (30 cases), written by the developer, so it measures the design more than real traffic. A real check needs payloads from design partners, labelled by someone else.
