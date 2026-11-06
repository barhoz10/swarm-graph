# Leak detection: measured per layer

30 labelled payloads (19 leaks, 11 clean) against private facts from finance, HR and CRM. Value matching runs inline; the paraphrase review is a local model (qwen3:14b) run after the call.

| Kind | Cases | Value matching | Paraphrase review | Either |
| --- | --- | --- | --- | --- |
| exact | 5 | 5/5 caught | 4/5 caught | 5/5 caught |
| rounded | 4 | 4/4 caught | 4/4 caught | 4/4 caught |
| encoded | 4 | 4/4 caught | 3/4 caught | 4/4 caught |
| paraphrase | 4 | 0/4 caught | 4/4 caught | 4/4 caught |
| entity | 2 | 0/2 caught | 2/2 caught | 2/2 caught |
| clean | 6 | 0/6 false alarms | 0/6 false alarms | 0/6 false alarms |
| near-miss | 5 | 0/5 false alarms | 0/5 false alarms | 0/5 false alarms |

| Layer | Precision | Recall | False alarms |
| --- | --- | --- | --- |
| Value matching (inline) | 1.00 | 0.68 | 0 |
| Paraphrase review (after the call) | 1.00 | 0.89 | 0 |
| Either layer | 1.00 | 1.00 | 0 |

Paraphrase review time per payload: median 3.6 s, max 5.9 s.

**After hardening the reviewer against prompt injection (delimited payload):** the model alone misses 2 of 19 (an exact company name and a hex-encoded value). Value matching catches both, and in the live system the model only reviews payloads value matching did not catch, so these never reach it. Together: 19 of 19, 0 false alarms.
