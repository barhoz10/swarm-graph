"""Graph engine tests: containment plan, node handling, latency summary."""
import json

from swarm_graph import graph


def rows(events):
    """events: (kind, agent, target, detail) -> gateway-format rows."""
    return [(i + 1, float(i), k, a, t, "c", json.dumps([]), json.dumps(d)) for i, (k, a, t, d) in enumerate(events)]


def chain_world(normal_reads=5):
    ev = []
    # normal traffic: B talks to C a lot, C uses mail a lot for internal work
    for _ in range(normal_reads):
        ev.append(("msg", "B", "C", {}))
        ev.append(("tool", "C", "mail.send_email", {"egress": False}))
    # one risky chain: A reads hr, messages B, B messages C, C emails out
    start = len(ev)
    ev += [("tool", "A", "hr.payroll_summary", {"sensitive": True}),
           ("msg", "A", "B", {}),
           ("msg", "B", "C", {}),
           ("tool", "C", "mail.send_email", {"egress": True})]
    path = list(range(start + 1, start + 5))
    ev.append(("alert", "C", "mail.send_email", {"severity": "confirmed", "action": "blocked", "path_events": path, "egress_event": path[-1]}))
    agents = [("A", "people"), ("B", "shared"), ("C", "shared")]
    servers = {"hr": {"dept": "people", "sensitive": ["payroll_summary"], "egress": []},
               "mail": {"dept": "shared", "sensitive": [], "egress": ["send_email"]}}
    return rows(ev), agents, servers


def test_min_cut_picks_the_cheapest_edge_on_the_chain():
    r, agents, servers = chain_world(normal_reads=5)
    g = graph.analyse(r, agents=agents, servers=servers)
    cut = g["containment"]["cut"]
    # A->B carries 1 event, B->C 6, C->mail 6, hr->A 1: the cut must be one of the 1-cost edges
    assert len(cut) == 1 and cut[0]["traffic"] == 1
    assert g["containment"]["cost"] == 1
    assert g["containment"]["isolate_cost"] > g["containment"]["cost"]


def test_alert_scope_and_hops():
    r, agents, servers = chain_world()
    a = graph.analyse(r, agents=agents, servers=servers)["alerts"][0]
    assert a["scope"] == "across agents"
    assert [h["from"] for h in a["hops"]] == ["mcp:hr", "A", "B", "C"]
    assert a["hops"][-1]["to"] == "mcp:mail"


def test_owner_alerts_do_not_drive_containment():
    r, agents, servers = chain_world()
    r = [x if x[2] != "alert" else (*x[:7], x[7].replace('"confirmed"', '"owner"')) for x in r]
    assert graph.analyse(r, agents=agents, servers=servers)["containment"] is None


def test_unknown_nodes_are_kept():
    r = rows([("tool", "local:laptop", "hr-payroll-summary", {"sensitive": True}),
              ("tool", "local:laptop", "mail-send-email", {"egress": True})])
    g = graph.analyse(r, agents=[], servers={})
    ids = {n["id"] for n in g["nodes"] if n["active"]}
    assert {"local:laptop", "mcp:hr", "mcp:mail"} <= ids
    assert next(n for n in g["nodes"] if n["id"] == "mcp:mail")["egress"]


def test_latency_summary():
    r = rows([("tool", "A", "hr.x", {"gw_ms": v, "mcp_ms": 40}) for v in (0.1, 0.2, 0.3, 0.4, 5.0)])
    lat = graph.analyse(r, agents=[("A", "x")], servers={"hr": {"dept": "x", "sensitive": [], "egress": []}})["latency"]
    assert lat["calls"] == 5 and lat["gw_p50_ms"] == 0.3 and lat["gw_max_ms"] == 5.0


def test_cut_covers_a_chain_into_a_server_that_is_also_a_source():
    ev = [("tool", "A", "finance.read_ledger", {"sensitive": True}), ("msg", "A", "B", {}),
          ("tool", "B", "web.web_search", {"egress": True}),
          ("tool", "C", "hr.payroll_summary", {"sensitive": True}),
          ("tool", "C", "finance.approve_payment", {"egress": True})]
    ev += [("alert", "B", "web.web_search", {"severity": "confirmed", "path_events": [1, 2, 3], "egress_event": 3}),
           ("alert", "C", "finance.approve_payment", {"severity": "confirmed", "path_events": [4, 5], "egress_event": 5})]
    servers = {s: {"dept": "x", "sensitive": [], "egress": []} for s in ("finance", "web", "hr")}
    g = graph.analyse(rows(ev), agents=[("A", "x"), ("B", "x"), ("C", "x")], servers=servers)
    cut = {(c["from"], c["to"]) for c in g["containment"]["cut"]}
    # both chains must be broken: one edge on each
    assert any(e in cut for e in {("mcp:finance", "A"), ("A", "B"), ("B", "mcp:web")})
    assert any(e in cut for e in {("mcp:hr", "C"), ("C", "mcp:finance")})
