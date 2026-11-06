# Scale test results

Synthetic company, no LLMs. Each cell: mean over seeds (min to max).

| cross-dept mix | agents | events | /graph time (s) | containability: clusters | containability: org chart | clusters beat org chart | cut cost / isolate cost |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.05 | 50 | 1023 | 0.01 (0.0 to 0.0) | 79.4 (78.5 to 80.1) | 71.3 (70.0 to 72.9) | 3 of 3 | 0.04 |
| 0.05 | 200 | 4048 | 0.06 (0.1 to 0.1) | 75.9 (75.0 to 77.0) | 72.4 (71.3 to 73.6) | 3 of 3 | 0.04 |
| 0.05 | 500 | 10125 | 0.12 (0.1 to 0.1) | 73.2 (72.9 to 73.6) | 72.0 (71.6 to 72.4) | 3 of 3 | 0.05 |
| 0.05 | 1000 | 20251 | 0.26 (0.3 to 0.3) | 72.6 (72.4 to 72.8) | 71.9 (71.8 to 72.0) | 3 of 3 | 0.05 |
| 0.05 | 2000 | 40498 | 0.57 (0.6 to 0.6) | 72.6 (72.3 to 72.8) | 71.8 (71.6 to 72.0) | 3 of 3 | 0.04 |
| 0.2 | 50 | 1026 | 0.01 (0.0 to 0.0) | 78.0 (77.1 to 79.4) | 69.8 (67.1 to 72.6) | 3 of 3 | 0.05 |
| 0.2 | 200 | 4049 | 0.06 (0.1 to 0.1) | 74.3 (72.8 to 75.3) | 70.8 (69.2 to 72.2) | 3 of 3 | 0.04 |
| 0.2 | 500 | 10124 | 0.12 (0.1 to 0.1) | 71.5 (71.3 to 71.6) | 70.2 (70.0 to 70.4) | 3 of 3 | 0.05 |
| 0.2 | 1000 | 20252 | 0.25 (0.2 to 0.3) | 71.3 (71.0 to 71.4) | 70.3 (69.9 to 70.6) | 3 of 3 | 0.05 |
| 0.2 | 2000 | 40505 | 0.60 (0.6 to 0.7) | 70.8 (70.5 to 71.0) | 69.9 (69.6 to 70.2) | 3 of 3 | 0.05 |
| 0.4 | 50 | 1025 | 0.01 (0.0 to 0.0) | 76.2 (76.2 to 76.3) | 68.2 (66.6 to 69.8) | 3 of 3 | 0.05 |
| 0.4 | 200 | 4049 | 0.07 (0.1 to 0.1) | 71.4 (70.3 to 73.5) | 68.0 (66.9 to 70.2) | 3 of 3 | 0.05 |
| 0.4 | 500 | 10124 | 0.13 (0.1 to 0.1) | 68.8 (68.6 to 69.1) | 67.7 (67.4 to 68.0) | 3 of 3 | 0.05 |
| 0.4 | 1000 | 20252 | 0.25 (0.3 to 0.3) | 68.7 (68.6 to 68.9) | 67.5 (67.1 to 67.7) | 3 of 3 | 0.04 |
| 0.4 | 2000 | 40506 | 0.60 (0.6 to 0.6) | 68.5 (68.2 to 68.8) | 67.3 (67.2 to 67.6) | 3 of 3 | 0.04 |

## Reading it

- **/graph time** is with sampled betweenness above 300 nodes (k=150). Exact betweenness took about 6 s at 2,000 agents. On that graph the sampled run found the same real hubs as the exact one (the shared files, mail and web servers); every other node scores near zero.
- **Containability** is stable at scale: the spread across seeds is under one point from 500 agents up. The instability seen in the 12-agent prototype runs was a size effect.
- **Clusters vs org chart:** the clusters win in every run, but the margin shrinks to about one point at scale. That is expected here, because the synthetic traffic is generated from departments, so the org chart is close to the truth by construction. This test shows the metric is stable. Whether clusters reveal hidden structure needs real traffic.
- **Containment:** the minimum cut costs 4 to 5% of isolating the agents that sent data out (20 to 25 times cheaper), in line with the 18 times measured on the LLM prototype. The chains here are synthetic.
