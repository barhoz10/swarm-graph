import json
import sqlite3

from swarm_graph import pilot_report


def test_report_names_fields_but_never_prints_values(tmp_path):
    db = tmp_path / "e.db"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE events (id INTEGER PRIMARY KEY, ts REAL, kind TEXT, agent TEXT, target TEXT, ctx TEXT, labels TEXT, detail TEXT)")
    ev = [(1, 0.0, "tool", "A", "hr.payroll_summary", "c", "[]", json.dumps({"sensitive": True})),
          (2, 1.0, "msg", "A", "B", "c", "[]", "{}"),
          (3, 2.0, "blocked", "B", "mail.send_email", "c", "[]", json.dumps({"reason": "confirmed leak", "args": {"body": "1,115,000"}})),
          (4, 3.0, "alert", "B", "mail.send_email", "c", '["hr"]', json.dumps({
              "severity": "confirmed", "action": "blocked", "matched": ["hr.total_salary_usd=1,115,000"],
              "path_events": [1, 2, 3], "egress_event": 3, "dest": "x@out.example"}))]
    con.executemany("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?)", ev)
    con.commit()
    text = pilot_report.build(db, "Test")
    assert "hr.total_salary_usd" in text and "1,115,000" not in text and "1115000" not in text
    assert "1 chain carried private data across agents" in text and "1 was blocked" in text
