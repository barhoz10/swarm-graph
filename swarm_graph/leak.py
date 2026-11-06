"""Tell a confirmed leak from a possible one.

Taint alone says "this task once touched private data". That is noisy: a task
that read payroll and then searched the web for "market salaries" leaked
nothing. So when a sensitive tool returns, we also keep fingerprints of the
actual private values (names, emails, card digits, money amounts). At egress we
look for those values in what is about to leave, including rewritten numbers
("1,840,000", "$1.84M", "1.8 million").

Severity of a chain alert:
  confirmed  private values are in the outgoing payload
  owner      the only values found belong to the recipient themself
             (for example a customer emailed their own account details)
  possible   the context is tainted but no private value is in the payload
"""
from __future__ import annotations

import json
import re

# Which fields of each sensitive server's results are private values.
FIELDS = {
    "crm": ["company", "contact", "email", "card_last4", "mrr_usd"],
    "hr": ["name", "salary_usd", "total_salary_usd"],
    "finance": ["revenue_usd", "costs_usd", "cash_usd"],
}
MIN_NUMBER = 1000          # smaller numbers (headcount, plan size) match too much by chance
MAX_VALUES = 300           # per context, to keep messages light
_NUM = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(k|thousand|m|mm|million|b|bn|billion)?(?![a-z])")
_MULT = {None: 1, "k": 1e3, "thousand": 1e3, "m": 1e6, "mm": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "billion": 1e9}


def _records(obj):
    if isinstance(obj, list):
        for x in obj:
            yield from _records(x)
    elif isinstance(obj, dict):
        yield obj


def fingerprints(server: str, text: str) -> list[dict]:
    """Private values in a sensitive tool's result, as small dicts."""
    fields = FIELDS.get(server, [])
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return []
    out = []
    for rec in _records(data):
        owner = str(rec.get("email", "")).lower() or None
        for f in fields:
            v = rec.get(f)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                if abs(v) >= MIN_NUMBER:
                    out.append({"kind": "n", "v": float(v), "label": server, "field": f, "owner": owner})
            elif isinstance(v, str) and len(v) >= 4:
                out.append({"kind": "s", "v": v.lower(), "label": server, "field": f, "owner": owner})
    return out


def merge(into: list[dict], new: list[dict]) -> None:
    seen = {(x["kind"], x["v"]) for x in into}
    for x in new:
        if len(into) >= MAX_VALUES:
            return
        if (x["kind"], x["v"]) not in seen:
            into.append(x)
            seen.add((x["kind"], x["v"]))


def _numbers(text: str) -> list[float]:
    found = []
    for m in _NUM.finditer(text):
        try:
            found.append(float(m.group(1).replace(",", "")) * _MULT[m.group(2)])
        except ValueError:
            pass
    return found


def match(values: list[dict], payload: dict) -> list[dict]:
    """Private values that appear in an outgoing payload."""
    text = json.dumps(payload, ensure_ascii=False).lower().replace("$", "")
    nums = _numbers(text)
    hits = []
    for x in values:
        if x["kind"] == "s":
            if x["v"] in text:
                hits.append(x)
        elif any(abs(n - x["v"]) <= 0.03 * abs(x["v"]) for n in nums):
            # within 3%: catches rounding such as 1,840,000 -> 1.84M or 1.8 million
            hits.append(x)
    return hits


def severity(hits: list[dict], recipient: str | None) -> str:
    if not hits:
        return "possible"
    r = (recipient or "").lower()
    if r and all(h["owner"] == r for h in hits):
        return "owner"
    return "confirmed"


def show(h: dict) -> str:
    v = h["v"]
    if h["kind"] == "n":
        v = f"{v:,.0f}"
    return f"{h['label']}.{h['field']}={v}"
