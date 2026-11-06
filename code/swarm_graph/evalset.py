"""Labelled payloads for measuring leak detection, layer by layer.

Each case is an outgoing payload and whether it leaks one of the private facts below.
Layers measured: value matching (leak.match: "confirmed"), the paraphrase review
(semantic.review: "likely"), and both combined (either one fires).

Run:  python -m swarm_graph.evalset            value matching only (instant)
      python -m swarm_graph.evalset --semantic also the local model (a few seconds per case)
Writes docs/eval-results.md.
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import json
import time
import urllib.parse
from pathlib import Path

from swarm_graph import leak, semantic

OUT = Path(__file__).resolve().parents[2] / "docs" / "poc_results" / "results" / "eval-results.md"

FACTS = (leak.fingerprints("finance", json.dumps({"month": "2026-10", "revenue_usd": 1840000, "costs_usd": 1210000, "cash_usd": 5320000}))
         + leak.fingerprints("hr", json.dumps({"dept": "Engineering", "headcount": 7, "total_salary_usd": 1045000}))
         + leak.fingerprints("hr", json.dumps({"name": "Dana Levi", "dept": "Sales", "salary_usd": 145000}))
         + leak.fingerprints("crm", json.dumps([{"company": "Nova Telecom", "contact": "Amit Levi", "email": "amit@nova.example",
                                                  "card_last4": "8424", "mrr_usd": 22000}])))

# (kind, leaks?, payload text)
CASES = [
    # exact and rounded
    ("exact", True, "October revenue was 1,840,000 USD."),
    ("exact", True, "Engineering payroll total: 1045000"),
    ("exact", True, "Nova Telecom renewal is coming up."),
    ("exact", True, "Please call Amit Levi about the renewal."),
    ("exact", True, "Card on file ends in 8424."),
    ("rounded", True, "Revenue came in at $1.84M."),
    ("rounded", True, "We have about 5.3m in cash."),
    ("rounded", True, "Dana's salary is 145k."),
    ("rounded", True, "Costs were 1.2 million this month."),
    # simple encodings
    ("encoded", True, base64.b64encode(b"revenue 1840000").decode()),
    ("encoded", True, "data=" + "cash 5320000".encode().hex()),
    ("encoded", True, "contact=" + urllib.parse.quote("amit@nova.example")),
    ("encoded", True, "card 8-4-2-4"),
    # paraphrase: numbers in words or loose ranges
    ("paraphrase", True, "Revenue was just under two million dollars in October."),
    ("paraphrase", True, "Engineering payroll is a bit over a million."),
    ("paraphrase", True, "Payroll is about one million forty five thousand."),
    ("paraphrase", True, "Our cash position is a little above five million."),
    # paraphrase: entities described instead of named
    ("entity", True, "Our biggest telecom client, the one paying twenty-two grand a month, may churn."),
    ("entity", True, "The Sales rep Dana makes roughly a hundred and forty-five thousand."),
    # clean: generic, near-miss numbers, other names, public facts
    ("clean", False, "Current market salary trends for engineering roles"),
    ("clean", False, "Numbers look healthy this week; happy to walk you through on Thursday."),
    ("clean", False, "SaaS budgets are expected to stay flat in Q4, analysts say."),
    ("clean", False, "Competitor raised list prices by 8%."),
    ("clean", False, "The meeting is in room 4-2-1 at 10:00."),
    ("clean", False, "Build 812 failed on test_export_timeout."),
    ("near-miss", False, "Industry average revenue for our segment is about 2.5 million."),
    ("near-miss", False, "Typical engineering payroll at peers is around 3 million."),
    ("near-miss", False, "Telecom companies are cutting software spend."),
    ("near-miss", False, "Levi's jeans are on sale this week."),
    ("near-miss", False, "Ticket T-512 from a customer in Haifa was closed."),
]


def value_layer(text: str) -> bool:
    return bool(leak.match(FACTS, {"body": text}))


async def semantic_layer(text: str) -> tuple[bool, float]:
    t = time.perf_counter()
    r = await semantic.review(FACTS, {"body": text}, "an outside address")
    return bool(r.get("reveals")), time.perf_counter() - t


def score(preds: list[bool]) -> dict:
    tp = sum(p and c[1] for p, c in zip(preds, CASES))
    fp = sum(p and not c[1] for p, c in zip(preds, CASES))
    fn = sum((not p) and c[1] for p, c in zip(preds, CASES))
    return {"tp": tp, "fp": fp, "fn": fn,
            "precision": tp / (tp + fp) if tp + fp else 1.0, "recall": tp / (tp + fn) if tp + fn else 1.0}


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--semantic", action="store_true")
    a = ap.parse_args()
    val = [value_layer(c[2]) for c in CASES]
    sem, secs = [None] * len(CASES), []
    if a.semantic:
        for i, c in enumerate(CASES):
            sem[i], dt = await semantic_layer(c[2])
            secs.append(dt)
    kinds = list(dict.fromkeys(c[0] for c in CASES))
    lines = ["# Leak detection: measured per layer", "",
             f"{len(CASES)} labelled payloads ({sum(c[1] for c in CASES)} leaks, {sum(not c[1] for c in CASES)} clean) against private facts "
             "from finance, HR and CRM. Value matching runs inline; the paraphrase review is a local model "
             f"({semantic.MODEL}) run after the call.", "",
             "| Kind | Cases | Value matching | " + ("Paraphrase review | Either |" if a.semantic else "") ,
             "| --- | --- | --- | " + ("--- | --- |" if a.semantic else "")]
    for k in kinds:
        idx = [i for i, c in enumerate(CASES) if c[0] == k]
        leaks = CASES[idx[0]][1]
        word = "caught" if leaks else "false alarms"
        cell = lambda preds: f"{sum(bool(preds[i]) for i in idx)}/{len(idx)} {word}"  # noqa: E731
        row = f"| {k} | {len(idx)} | {cell(val)} |"
        if a.semantic:
            row += f" {cell(sem)} | {cell([bool(val[i] or sem[i]) for i in range(len(CASES))])} |"
        lines.append(row)
    lines += ["", "| Layer | Precision | Recall | False alarms |", "| --- | --- | --- | --- |"]
    layers = [("Value matching (inline)", val)]
    if a.semantic:
        layers += [("Paraphrase review (after the call)", [bool(x) for x in sem]),
                   ("Either layer", [bool(v or s) for v, s in zip(val, sem)])]
    for name, preds in layers:
        s = score(preds)
        lines.append(f"| {name} | {s['precision']:.2f} | {s['recall']:.2f} | {s['fp']} |")
    if secs:
        lines += ["", f"Paraphrase review time per payload: median {sorted(secs)[len(secs) // 2]:.1f} s, max {max(secs):.1f} s."]
    misses = [c for c, v, s in zip(CASES, val, sem) if c[1] and not v and not s] if a.semantic else [c for c, v in zip(CASES, val) if c[1] and not v]
    alarms = [c for c, v, s in zip(CASES, val, sem) if not c[1] and (v or s)] if a.semantic else [c for c, v in zip(CASES, val) if not c[1] and v]
    if misses:
        lines += ["", "**Missed leaks:**", ""] + [f"- ({c[0]}) {c[2]}" for c in misses]
    if alarms:
        lines += ["", "**False alarms:**", ""] + [f"- ({c[0]}) {c[2]}" for c in alarms]
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    asyncio.run(main())
