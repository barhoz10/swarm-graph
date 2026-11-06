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

import base64
import json
import os
import re
import urllib.parse

# Which fields of each sensitive server's results are private values.
FIELDS = {
    "crm": ["company", "contact", "email", "card_last4", "mrr_usd"],
    "hr": ["name", "salary_usd", "total_salary_usd"],
    "finance": ["revenue_usd", "costs_usd", "cash_usd"],
}
# Fields that raise an alert in egress but never block on their own. A company name in a web search
# is usually the job itself (scoring a lead); amounts, people, emails and card digits still block.
ALERT_ONLY = set(filter(None, os.environ.get("SWARM_ALERT_ONLY_FIELDS", "company").split(",")))
MIN_NUMBER = 1000          # smaller numbers (headcount, plan size) match too much by chance
MAX_VALUES = 300           # per context, to keep messages light
# A number is the whole digit run ((?!\d) stops backtracking to a shorter one), then an optional
# scale word that is not part of a longer word: "1840000usd" is 1840000, "1.84mil" is 1.84 million,
# "12 months" is 12.
_NUM = re.compile(r"(\d[\d,]*(?:\.\d+)?)(?![\d.,]\d)(?:\s*(thousand|million|billion|mil|mm|bn|k|m|b)(?![a-z]))?")
_MULT = {None: 1, "k": 1e3, "thousand": 1e3, "m": 1e6, "mm": 1e6, "mil": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "billion": 1e9}
TOLERANCE = 0.03   # only for numbers written in rounded form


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


def _numbers(text: str) -> list[tuple[float, bool]]:
    """(value, rounded) for every number. rounded = written with a scale word or decimals ("$1.84M",
    "1.8 million", "1840k"): those match within TOLERANCE. Plain digits ("1,210", "T-1210") must match exactly."""
    found = []
    for m in _NUM.finditer(text):
        try:
            found.append((float(m.group(1).replace(",", "")) * _MULT[m.group(2)], bool(m.group(2)) or "." in m.group(1)))
        except ValueError:
            pass
    return found


def _num_hit(found: list[tuple[float, bool]], v: float) -> bool:
    return any(abs(n - v) <= (TOLERANCE * abs(v) if rounded else 0.5) for n, rounded in found)


_B64 = re.compile(r"[A-Za-z0-9+/_-]{12,}={0,2}")
_HEX = re.compile(r"\b(?:[0-9a-fA-F]{2}){6,}\b")
_SPACED_DIGITS = re.compile(r"(?<!\d)\d(?:[ .\-_/]\d){3,}(?!\d)")


def _views(raw: str) -> str:
    """The payload plus decoded and normalized forms of it, so simple encodings don't hide values:
    URL encoding, base64 and hex chunks, digits split by separators ("8 4 2 4"), reversed text."""
    views = [raw]
    try:
        views.append(urllib.parse.unquote_plus(raw))
    except Exception:  # noqa: BLE001
        pass
    for m in _B64.finditer(raw):
        chunk = m.group(0)
        for dec in (base64.b64decode, base64.urlsafe_b64decode):
            try:
                out = dec(chunk + "=" * (-len(chunk) % 4)).decode("utf-8")
            except Exception:  # noqa: BLE001
                continue
            if out.isprintable():
                views.append(out)
                break
    for m in _HEX.finditer(raw):
        try:
            out = bytes.fromhex(m.group(0)).decode("utf-8")
            if out.isprintable():
                views.append(out)
        except Exception:  # noqa: BLE001
            pass
    joined = "\n".join(views)
    views.append(_SPACED_DIGITS.sub(lambda m: re.sub(r"\D", "", m.group(0)), joined))
    return "\n".join(views)


def _reversed_digits(raw: str) -> list[tuple[float, bool]]:
    """Digit runs read backwards ("0005401" -> 1045000), matched exactly only: a reversed number with
    a tolerance would turn random IDs into leaks."""
    return [(float(d[::-1]), False) for d in re.findall(r"\d{4,}", raw)]


def match(values: list[dict], payload: dict) -> list[dict]:
    """Private values that appear in an outgoing payload, also under simple encodings."""
    raw = json.dumps(payload, ensure_ascii=False)
    text = _views(raw).lower().replace("$", "")
    nums = _numbers(text) + _reversed_digits(text)
    text = text + "\n" + text[::-1]   # reversed strings ("elpmaxe.dlrowhtron@rin") are still matched exactly
    hits = []
    # Longest strings first, and each match consumes its text, so a short value inside a longer one
    # ("northwind" inside "northwind 2" or "nir@northwind.example") doesn't count as a second hit.
    for x in sorted((v for v in values if v["kind"] == "s"), key=lambda v: -len(v["v"])):
        if x["v"] in text:
            hits.append(x)
            text = text.replace(x["v"], "\x00")
    for x in values:
        if x["kind"] == "s":
            continue
        if _num_hit(nums, x["v"]):   # exact, or within 3% when written rounded (1.84M, 1.8 million)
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


def redact(obj, values: list[dict]):
    """A copy of obj (args dict, message text) with private values masked as [label.field].
    Strings: exact, case-insensitive occurrences. Numbers: digit runs within 3% of a private amount."""
    strings = sorted({x["v"] for x in values if x["kind"] == "s"}, key=len, reverse=True)
    names = {x["v"]: f"[{x['label']}.{x['field']}]" for x in values if x["kind"] == "s"}
    nums = [(x["v"], f"[{x['label']}.{x['field']}]") for x in values if x["kind"] == "n"]

    def one(text: str) -> str:
        for sv in strings:
            text = re.sub(re.escape(sv), names[sv], text, flags=re.IGNORECASE)

        def num(m):
            try:
                n = float(m.group(1).replace(",", "")) * _MULT[(m.group(2) or "").lower() or None]
            except (ValueError, KeyError):
                return m.group(0)
            rounded = bool(m.group(2)) or "." in m.group(1)
            for v, tag in nums:
                if abs(n - v) <= (TOLERANCE * abs(v) if rounded else 0.5):
                    return tag
            return m.group(0)
        return re.sub(r"\$?" + _NUM.pattern, num, text, flags=re.IGNORECASE)

    if isinstance(obj, str):
        return one(obj)
    if isinstance(obj, dict):
        return {k: redact(v, values) for k, v in obj.items()}
    if isinstance(obj, list):
        return [redact(v, values) for v in obj]
    if isinstance(obj, (int, float)) and not isinstance(obj, bool):
        return one(str(obj)) if any(abs(obj - v) <= 0.5 for v, _ in nums) else obj
    return obj


SPLIT_MIN = 6   # only long values are checked across calls; short ones would match by chance


def match_split(values: list[dict], history: list[str], payload: dict) -> list[dict]:
    """Private values spread over several egress calls of one task ("1,8" then "40,000").
    Joins the recent payloads in order: digits are checked as one run, strings with spaces collapsed."""
    texts = history + [json.dumps(payload, ensure_ascii=False)]
    joined = "".join(texts).lower()
    digits = re.sub(r"\D", "", "".join(texts))
    letters = re.sub(r"[^a-z0-9@.]", "", joined)
    hits = []
    for x in values:
        if x["kind"] == "n":
            d = str(int(x["v"]))
            if len(d) >= SPLIT_MIN and d in digits:
                hits.append(x)
        elif len(x["v"]) >= SPLIT_MIN and re.sub(r"[^a-z0-9@.]", "", x["v"]) in letters:
            hits.append(x)
    return hits


_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+")
RECIPIENT_KEYS = ("to", "cc", "bcc")


def external_recipients(args: dict, internal_domain: str = "", keys=RECIPIENT_KEYS) -> list[str]:
    """Every recipient outside the company, from to/cc/bcc (strings, comma lists, lists, display names).
    A mail call is internal only if ALL its recipients are internal: "x@evil.com, ceo@acme.example" is not.
    A non-empty recipient field with no parsable address counts as external (unknown destination)."""
    dom = "@" + internal_domain.lower() if internal_domain else None
    out = []
    for k in keys:
        v = args.get(k)
        if v is None:
            continue
        for item in (v if isinstance(v, (list, tuple)) else [v]):
            addrs = _EMAIL.findall(str(item))
            if not addrs and str(item).strip():
                out.append(str(item).strip().lower())
            out += [a.lower() for a in addrs if not (dom and a.lower().endswith(dom))]
    return out


def single_recipient(externals: list[str]) -> str | None:
    """The one outside recipient, for the owner rule; None when there are several (never 'owner')."""
    return externals[0] if len(externals) == 1 else None
