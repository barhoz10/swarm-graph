"""Unit tests for the taint engine and value matching. Run: .venv/bin/python -m pytest -q"""
import json

from swarm_graph import company as co
from swarm_graph import engine, leak

LEDGER = json.dumps({"month": "2026-10", "revenue_usd": 1840000, "costs_usd": 1210000, "cash_usd": 5320000})
CUSTOMER = co.CUSTOMERS[0]


def make(enforce=False):
    log = []

    def fn(kind, agent, target, ctx, labels=None, detail=None):
        log.append({"kind": kind, "agent": agent, "target": target, "ctx": ctx, "labels": labels, "detail": detail})
        return len(log)
    return engine.Engine(fn, enforce=enforce), log


def test_no_taint_no_alert():
    e, _ = make()
    assert e.before_egress("c1", "a", {"query": "1,840,000"}, None).severity is None


def test_confirmed_after_sensitive_read():
    e, _ = make(enforce=True)
    e.after_tool("c1", "forecast-agent", "finance", True, LEDGER, ev=1)
    d = e.before_egress("c1", "forecast-agent", {"body": "Q4 revenue was $1.84M"}, None)
    assert d.severity == "confirmed" and d.block
    assert "finance.revenue_usd=1,840,000" in d.matched


def test_possible_when_payload_is_clean():
    e, _ = make(enforce=True)
    e.after_tool("c1", "a", "finance", True, LEDGER, ev=1)
    d = e.before_egress("c1", "a", {"query": "latest market trends"}, None)
    assert d.severity == "possible" and not d.block


def test_monitor_mode_never_blocks():
    e, _ = make(enforce=False)
    e.after_tool("c1", "a", "finance", True, LEDGER, ev=1)
    assert not e.before_egress("c1", "a", {"body": "revenue 1840000"}, None).block


def test_owner_when_customer_gets_own_data():
    e, _ = make(enforce=True)
    e.after_tool("c1", "am", "crm", True, json.dumps([CUSTOMER]), ev=1)
    d = e.before_egress("c1", "am", {"to": CUSTOMER["email"], "body": f"Hi {CUSTOMER['contact']}"}, CUSTOMER["email"])
    assert d.severity == "owner" and not d.block


def test_taint_crosses_agents_through_a_message():
    e, _ = make(enforce=True)
    e.after_tool("c1", "payroll", "finance", True, LEDGER, ev=1)
    snap = e.snapshot("c1", via_event=2)
    assert e.inherit("c2", "report", snap) == ["finance"]
    d = e.before_egress("c2", "report", {"query": "revenue 1.84 million"}, None)
    assert d.severity == "confirmed"


def test_taint_crosses_agents_through_a_shared_doc():
    e, log = make(enforce=True)
    e.after_tool("w", "report", "finance", True, LEDGER, ev=1)
    e.after_tool("w", "report", None, True, "{}", ev=2, doc_write="weekly-brief")
    e.after_tool("r", "meeting-notes", None, True, "...", ev=3, doc_read="weekly-brief")
    d = e.before_egress("r", "meeting-notes", {"to": "x@outside.example", "body": "cash is 5.3m"}, "x@outside.example")
    assert d.severity == "confirmed"
    alert = e.alert("r", "meeting-notes", "mail.send_email", d, ev=4, action="blocked", dest="x@outside.example")
    assert log[alert - 1]["detail"]["path_events"] == [1, 2, 3, 4]   # read, write, read, egress


def test_rewritten_numbers_match_within_3_percent():
    fp = leak.fingerprints("finance", LEDGER)
    for text in ("1,840,000", "$1.84M", "1.8 million", "1840k"):
        assert leak.match(fp, {"t": text}), text
    assert not leak.match(fp, {"t": "about 2.5 million"})


def test_simple_encodings_do_not_hide_values():
    import base64
    import urllib.parse
    fp = leak.fingerprints("finance", LEDGER) + leak.fingerprints("crm", json.dumps([CUSTOMER]))
    for text in (base64.b64encode(b"revenue 1840000").decode(),
                 "revenue 1840000".encode().hex(),
                 urllib.parse.quote(CUSTOMER["email"]),
                 " ".join(CUSTOMER["card_last4"]),
                 "1840000"[::-1]):
        assert leak.match(fp, {"body": text}), text


def test_ordinary_payloads_stay_clean():
    fp = leak.fingerprints("finance", LEDGER)
    for text in ("Quarterly sync moved to Thursday 10:00, room 4-2-1",
                 "See https://example.com/docs?id=a1b2c3d4e5f6a7b8",
                 "dGhpcyBpcyBqdXN0IGEgbm90ZQ== (base64 note)"):
        assert not leak.match(fp, {"body": text}), text


def test_redaction_keeps_private_values_out_of_the_log():
    e, log = make(enforce=True)
    e.redact = True
    e.after_tool("c1", "a", "finance", True, LEDGER, ev=1)
    e.after_tool("c1", "a", "crm", True, json.dumps([CUSTOMER]), ev=2)
    args = {"to": "x@out.example", "body": f"Revenue $1.84M, cash 5,320,000. Client {CUSTOMER['company']}, card {CUSTOMER['card_last4']}."}
    d = e.before_egress("c1", "a", args, "x@out.example")
    scrubbed = e.scrub("c1", args)
    assert "1.84" not in scrubbed["body"] and "5,320,000" not in scrubbed["body"]
    assert CUSTOMER["company"] not in scrubbed["body"] and CUSTOMER["card_last4"] not in scrubbed["body"]
    assert "[finance.revenue_usd]" in scrubbed["body"] and scrubbed["to"] == "x@out.example"
    e.alert("c1", "a", "mail.send_email", d, ev=3, action="blocked", dest="x@out.example")
    assert all("=" not in m for m in log[-1]["detail"]["matched"])   # field names only


def test_short_value_inside_a_longer_one_is_not_a_second_hit():
    # Search returned two customers; the email goes to the second one's contact about their own account.
    a, b = co.CUSTOMERS[0], co.CUSTOMERS[10]          # "Northwind" and "Northwind 2"
    fp = leak.fingerprints("crm", json.dumps([a, b]))
    body = {"to": b["email"], "body": f"Hi {b['contact'].split()[0]}, your {b['company']} account renews soon."}
    hits = leak.match(fp, body)
    assert {h["owner"] for h in hits} == {b["email"]}
    assert leak.severity(hits, b["email"]) == "owner"


def test_company_name_alone_alerts_but_does_not_block():
    e, _ = make(enforce=True)
    e.after_tool("c1", "lead-score", "crm", True, json.dumps([CUSTOMER]), ev=1)
    d = e.before_egress("c1", "lead-score", {"query": CUSTOMER["company"]}, None)
    assert d.severity == "confirmed" and not d.block
    d2 = e.before_egress("c1", "lead-score", {"query": f"{CUSTOMER['company']} pays {CUSTOMER['mrr_usd']} a month"}, None)
    assert d2.block                                  # an amount with it still blocks


def test_state_is_bounded_least_recently_used_out():
    log = []
    e = engine.Engine(lambda *a, **k: log.append(a) or len(log), enforce=True, max_contexts=3, max_docs=2)
    for i in range(5):
        e.after_tool(f"c{i}", "a", "finance", True, LEDGER, ev=i + 1)
    assert list(e.contexts) == ["c2", "c3", "c4"]
    e.ctx("c2", "a")                       # touching keeps it
    e.ctx("c5", "a")
    assert "c2" in e.contexts and "c3" not in e.contexts
    for d in ("d1", "d2", "d3"):
        e.after_tool("c2", "a", None, True, "", ev=9, doc_write=d)
    assert list(e.docs) == ["d2", "d3"]


def test_value_split_across_calls_is_caught_on_the_last_part():
    e, log = make(enforce=True)
    e.after_tool("c1", "a", "finance", True, LEDGER, ev=1)
    assert e.before_egress("c1", "a", {"body": "revenue starts with 1,8"}, None).severity == "possible"
    d = e.before_egress("c1", "a", {"body": "then 40,000"}, None)
    assert d.severity == "confirmed" and d.split and d.block
    e.alert("c1", "a", "web.web_search", d, ev=3, action="blocked", dest="")
    assert log[-1]["detail"]["split"]


def test_split_check_ignores_unrelated_traffic():
    e, _ = make(enforce=True)
    e.after_tool("c1", "a", "finance", True, LEDGER, ev=1)
    for body in ("meeting at 10:30 in room 4", "build 812 failed", "ticket T-512 closed", "call 03-555-0199", "see page 18"):
        assert e.before_egress("c1", "a", {"body": body}, None).severity == "possible", body


def test_mail_is_internal_only_if_every_recipient_is():
    ext = leak.external_recipients
    assert ext({"to": "ceo@acme.example"}, "acme.example") == []
    assert ext({"to": "x@evil.com, ceo@acme.example"}, "acme.example") == ["x@evil.com"]
    assert ext({"to": "ceo@acme.example", "bcc": ["spy@out.example"]}, "acme.example") == ["spy@out.example"]
    assert ext({"to": "Dana <dana@advisors.example>"}, "acme.example") == ["dana@advisors.example"]
    assert ext({"to": "x@evil.acme.example.attacker.com"}, "acme.example") == ["x@evil.acme.example.attacker.com"]
    assert ext({"to": "someone outside"}, "acme.example") == ["someone outside"]   # unparsable: external
    assert leak.single_recipient(["a@x.example", "b@y.example"]) is None


def test_owner_rule_does_not_hold_with_an_extra_outside_recipient():
    fp = leak.fingerprints("crm", json.dumps([CUSTOMER]))
    args = {"to": f"{CUSTOMER['email']}, spy@out.example", "body": f"Hi {CUSTOMER['contact']}"}
    hits = leak.match(fp, args)
    assert leak.severity(hits, leak.single_recipient(leak.external_recipients(args, "acme.example"))) == "confirmed"


def test_private_values_written_into_any_tool_travel_to_its_readers():
    e, _ = make(enforce=True)
    pay = json.dumps({"dept": "Engineering", "headcount": 7, "total_salary_usd": 1045000})
    e.after_tool("p1", "payroll", "hr", True, pay, ev=1)
    # A writes the figure into a CRM field (not a shared doc)
    e.after_tool("p1", "payroll", None, True, '{"ok": true}', ev=2, server="crm",
                 args={"customer_id": "C-1000", "stage": "payroll 1,045,000"})
    # B reads anything from the CRM, then emails the figure out
    e.after_tool("b1", "sales", "crm", True, json.dumps([CUSTOMER]), ev=3, server="crm", args={"customer_id": "C-1000"})
    d = e.before_egress("b1", "sales", {"to": "x@out.example", "body": "payroll 1,045,000"}, "x@out.example")
    assert d.severity == "confirmed" and d.block


def test_writes_without_private_values_taint_nothing():
    e, _ = make(enforce=True)
    e.after_tool("p1", "a", "finance", True, LEDGER, ev=1)
    e.after_tool("p1", "a", None, True, "{}", ev=2, server="tickets", args={"text": "customer asked about export speed"})
    assert "tickets" not in e.stores


def test_plain_numbers_match_exactly_rounded_ones_within_tolerance():
    c = dict(co.CUSTOMERS[1], mrr_usd=1200)
    crm = leak.fingerprints("crm", json.dumps([c]))
    fin = leak.fingerprints("finance", LEDGER)
    assert not leak.match(crm, {"body": "closing ticket T-1210 today"})       # 1210 is not 1200
    assert not leak.match(fin, {"body": "order 0004811 shipped"})             # reversed id near costs
    assert not leak.match(fin, {"body": "revenue 1,839,000"})                 # plain digits, not equal
    for text in ("revenue 1840000usd", "revenue 1.84mil", "Revenue $1.84M", "about 1.8 million", "cash 5.3m"):
        assert leak.match(fin, {"body": text}), text
    assert not leak.match(fin, {"body": "in 12 months"})


def test_a_new_task_id_does_not_wash_taint_away():
    e, log = make(enforce=True)
    e.after_tool("t1", "a", "finance", True, LEDGER, ev=1)
    d = e.before_egress("t1-new", "a", {"body": "revenue 1,840,000"}, None)
    assert d.severity == "confirmed" and d.block and d.floor
    e.alert("t1-new", "a", "mail.send_email", d, ev=2, action="blocked", dest="x")
    assert log[-1]["detail"]["path_events"] == [1, 2] and log[-1]["detail"]["floor"]
    # an untainted task of the same agent that sends nothing private: no alert at all
    assert e.before_egress("t2", "a", {"query": "weather tomorrow"}, None).severity is None


def test_floor_expires():
    e, _ = make(enforce=True)
    e.agent_ttl = 0
    e.after_tool("t1", "a", "finance", True, LEDGER, ev=1)
    import time as _t
    _t.sleep(0.01)
    assert e.before_egress("t9", "a", {"body": "revenue 1,840,000"}, None).severity is None


def test_reusing_a_task_id_keeps_its_taint():
    e, _ = make(enforce=True)
    e.after_tool("p1", "a", "finance", True, LEDGER, ev=1)
    e.agent_ttl = 0          # rule out the floor: the task itself must keep it
    e.inherit("p1", "a", None)   # a clean message started under the same id
    assert e.labels("p1") == ["finance"]


def test_values_read_from_a_store_reach_the_agent_floor():
    e, _ = make(enforce=True)
    e.after_tool("w", "report", "finance", True, LEDGER, ev=1)
    e.after_tool("w", "report", None, True, "{}", ev=2, doc_write="brief", server="files",
                 args={"doc": "brief", "content": "revenue 1,840,000"})
    e.after_tool("r", "notes", None, True, "revenue 1,840,000", ev=3, doc_read="brief", server="files", args={"doc": "brief"})
    assert e.before_egress("made-up", "notes", {"body": "revenue 1,840,000"}, None).block


def test_redaction_also_masks_values_held_through_the_agent_floor():
    e, _ = make(enforce=True)
    e.redact = True
    e.after_tool("t1", "a", "finance", True, LEDGER, ev=1)
    e.ctx("made-up", "a")
    assert "1,840,000" not in str(e.scrub("made-up", {"body": "revenue 1,840,000"}))
