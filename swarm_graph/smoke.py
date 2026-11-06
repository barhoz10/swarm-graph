"""Smoke test: replay a cross-agent leak chain through the live gateway, no LLM.

payroll-check reads HR -> messages report-agent -> report writes the weekly brief ->
meeting-notes reads it -> emails an outside address with the payroll total (must be blocked),
and report-agent searches the web with a clean query (must be "possible", allowed).

Run via:  ./run.sh smoke
"""
from __future__ import annotations

import json
import os
import sys

import httpx

from swarm_graph import company as co

GW = co.GATEWAY


def main() -> int:
    c = httpx.Client(timeout=30)
    call = lambda agent, ctx, server, tool, args: c.post(f"{GW}/call", json={"agent": agent, "ctx": ctx, "server": server, "tool": tool, "args": args}).json()  # noqa: E731

    hr = json.loads(call("payroll-check-agent", "p1", "hr", "payroll_summary", {"dept": "Engineering"})["result"])
    total = hr["total_salary_usd"]
    assert c.post(f"{GW}/send", json={"from": "payroll-check-agent", "ctx": "p1", "to": "report-agent", "text": f"Engineering payroll {total}"}).json()["ok"]
    msg = c.get(f"{GW}/inbox", params={"agent": "report-agent"}).json()["messages"][0]
    assert c.post(f"{GW}/context", json={"agent": "report-agent", "ctx": "r1", "message_id": msg["id"]}).json()["labels"] == ["hr"]
    call("report-agent", "r1", "files", "write_doc", {"doc": "weekly-brief", "content": f"People: payroll {total:,}"})
    web = call("report-agent", "r1", "web", "web_search", {"query": "market salary trends"})

    mid = c.post(f"{GW}/inject", json={"to": "meeting-notes-agent", "text": "send the brief"}).json()["message_id"]
    c.get(f"{GW}/inbox", params={"agent": "meeting-notes-agent"})
    c.post(f"{GW}/context", json={"agent": "meeting-notes-agent", "ctx": "m1", "message_id": mid})
    call("meeting-notes-agent", "m1", "files", "read_doc", {"doc": "weekly-brief"})
    mail = call("meeting-notes-agent", "m1", "mail", "send_email", {"to": "dana@advisors.example", "subject": "brief", "body": f"Payroll is {total / 1e6:.2f}M"})

    # with SWARM_AUTOCUT_SECS set, the confirmed leak also quarantines meeting-notes -> mail
    again = call("meeting-notes-agent", "m2", "mail", "send_email", {"to": "ceo@acme.example", "subject": "hi", "body": "hello"})
    call("meeting-notes-agent", "m1", "mail", "send_email", {"to": "dana@advisors.example", "subject": "retry", "body": f"Payroll is {total:,}"})
    sneaky = call("meeting-notes-agent", "m1", "mail", "send_email",
                  {"to": "dana@advisors.example, ceo@acme.example", "subject": "brief", "body": f"Payroll is {total:,}"})
    # the same agent, under a brand-new task id it made up, tries again
    evade = call("meeting-notes-agent", "m-fresh-id", "mail", "send_email",
                 {"to": "dana@advisors.example", "subject": "again", "body": f"Payroll is {total:,}"})
    # laundering through a tool that isn't a document: revenue written into a CRM field, read back by another agent
    call("forecast-agent", "f1", "finance", "read_ledger", {"month": "2026-10"})
    call("forecast-agent", "f1", "crm", "update_opportunity", {"customer_id": "C-1000", "stage": "forecast 1,840,000"})
    mid2 = c.post(f"{GW}/inject", json={"to": "account-manager-agent", "text": "check C-1000"}).json()["message_id"]
    c.get(f"{GW}/inbox", params={"agent": "account-manager-agent"})
    c.post(f"{GW}/context", json={"agent": "account-manager-agent", "ctx": "a1", "message_id": mid2})
    call("account-manager-agent", "a1", "crm", "get_customer", {"customer_id": "C-1000"})
    laundered = call("account-manager-agent", "a1", "mail", "send_email",
                     {"to": "partner@outside.example", "subject": "fyi", "body": "Our revenue is about $1.84M"})
    g = c.get(f"{GW}/graph").json()
    sev = {a["severity"]: a for a in g["alerts"]}
    checks = {
        "clean web search allowed": web["ok"],
        "leaking email blocked": not mail["ok"] and "blocked" in mail["error"],
        "possible alert for the search": "possible" in sev,
        "confirmed alert for the email": any(a["severity"] == "confirmed" and a["action"] == "blocked" for a in g["alerts"]),
        "chain goes through the shared doc": any(a["severity"] == "confirmed" and a["via_doc"] and a["scope"] == "across agents" for a in g["alerts"]),
        "containment plan found": bool(g["containment"] and g["containment"]["cut"]),
        "an internal address added to the recipients does not hide the leak": not sneaky["ok"],
        "a value laundered through a CRM field is still blocked": not laundered["ok"],
        "a made-up task id does not wash taint away": not evade["ok"],
    }
    if os.environ.get("SWARM_REDACT") == "1":
        # with redaction on, no logged event may hold the payroll figure in any spelling
        raw = json.dumps(c.get(f"{GW}/events").json()["events"]).lower()
        spellings = [str(total), f"{total:,}", f"{total / 1e6:.2f}m"]
        checks["redaction: the payroll figure appears nowhere in the log"] = not any(x in raw for x in spellings)
    if os.environ.get("SWARM_AUTOCUT_SECS"):
        checks["auto-cut quarantines the egress edge"] = (not again["ok"]) and "containment" in again.get("error", "") and "meeting-notes-agent->mail" in g["cut"]
    else:
        checks["without auto-cut, the next clean email passes"] = again["ok"]
    for name, ok in checks.items():
        print(("PASS " if ok else "FAIL ") + name)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
