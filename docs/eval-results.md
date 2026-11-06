# Leak detection: measured per layer

30 labelled payloads (19 leaks, 11 clean) against private facts from finance, HR and CRM. Value matching runs inline; the paraphrase review is a local model (qwen3:14b) run after the call.

| Kind | Cases | Value matching | 
| --- | --- | --- | 
| exact | 5 | 5/5 caught |
| rounded | 4 | 4/4 caught |
| encoded | 4 | 4/4 caught |
| paraphrase | 4 | 0/4 caught |
| entity | 2 | 0/2 caught |
| clean | 6 | 0/6 false alarms |
| near-miss | 5 | 0/5 false alarms |

| Layer | Precision | Recall | False alarms |
| --- | --- | --- | --- |
| Value matching (inline) | 1.00 | 0.68 | 0 |

**Missed leaks:**

- (paraphrase) Revenue was just under two million dollars in October.
- (paraphrase) Engineering payroll is a bit over a million.
- (paraphrase) Payroll is about one million forty five thousand.
- (paraphrase) Our cash position is a little above five million.
- (entity) Our biggest telecom client, the one paying twenty-two grand a month, may churn.
- (entity) The Sales rep Dana makes roughly a hundred and forty-five thousand.
