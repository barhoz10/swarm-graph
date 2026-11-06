"""Graph engine over the gateway's live events.

From raw events it builds the interaction graph (agents and MCP servers as
nodes, observed tool calls and messages as edges) and computes:

- hubs: betweenness centrality (who sits on the most shortest paths)
- clusters: Louvain communities on observed traffic, compared with the org chart
- containability: 100 x (1 - average conductance) of a partition. High means
  the groups talk mostly inside themselves, so an incident can be fenced in
- alerts: each chain alert with its hops and severity
- surgical containment: the cheapest set of edges whose cut breaks every risky
  chain seen so far (a minimum cut from private-data sources to ways out), with
  cost = how much normal traffic that cut would stop, compared with isolating
  the agents that sent data out
- gateway latency: overhead the gateway adds per call, apart from the backend
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from statistics import median

import networkx as nx

from swarm_graph import company as co

RISKY = {"confirmed": 3, "likely": 2, "possible": 1}
SAMPLE_ABOVE = 300   # nodes; above this, betweenness is sampled
SAMPLE_K = 150       # sampled source nodes   # severities a containment plan must break; "owner" is expected traffic


def _srv(name: str) -> str:
    return f"mcp:{name}"


def _parse(rows):
    out = []
    for r in rows:
        target = r[4] or ""
        # ContextForge names tools "server-tool"; the engine's form is "server.tool"
        if r[2] in ("tool", "alert", "blocked") and "." not in target and "-" in target:
            target = target.replace("-", ".", 1)
        out.append({"id": r[0], "ts": r[1], "kind": r[2], "agent": r[3], "target": target, "ctx": r[5],
                    "labels": json.loads(r[6]), "detail": json.loads(r[7])})
    return out


def _conductance_score(g: nx.Graph, parts: list[set]) -> float | None:
    vol_all = sum(d for _, d in g.degree(weight="weight"))
    if not vol_all:
        return None
    total, weight_sum = 0.0, 0.0
    for p in parts:
        p = p & set(g)
        if not p or len(p) == len(g):
            continue
        vol = sum(d for _, d in g.degree(p, weight="weight"))
        denom = min(vol, vol_all - vol)
        if denom <= 0:
            continue
        cut = nx.cut_size(g, p, weight="weight")
        total += (cut / denom) * vol
        weight_sum += vol
    if not weight_sum:
        return None
    return round(100 * (1 - total / weight_sum), 1)


def _pct(xs, q):
    if not xs:
        return None
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(q * len(xs)))], 2)


def analyse(rows, agents: list | None = None, servers: dict | None = None) -> dict:
    """agents/servers default to the simulated company; the scale test passes its own."""
    agents = agents if agents is not None else co.AGENTS
    servers = servers if servers is not None else co.SERVERS
    agent_dept = {a[0]: a[1] for a in agents}
    ev = _parse(rows)
    by_id = {e["id"]: e for e in ev}

    # ---------------------------------------------------------- interaction graph
    traffic = Counter()                       # (a, b) undirected-ish key for viz/metrics
    for e in ev:
        if e["kind"] == "tool":
            traffic[(e["agent"], _srv(e["target"].split(".")[0]))] += 1
        elif e["kind"] == "msg":
            traffic[(e["agent"], e["target"])] += 1
    g = nx.Graph()
    for (a, b), w in traffic.items():
        if g.has_edge(a, b):
            g[a][b]["weight"] += w
        else:
            g.add_edge(a, b, weight=w)

    # Exact betweenness is O(nodes x edges). Past ~300 nodes, estimate it from a fixed sample of
    # source nodes (Brandes-Pich sampling): hub ranking stays stable at a fraction of the cost.
    if len(g) <= 2:
        between = {}
    elif len(g) <= SAMPLE_ABOVE:
        between = nx.betweenness_centrality(g)
    else:
        between = nx.betweenness_centrality(g, k=SAMPLE_K, seed=1)
    communities = nx.community.louvain_communities(g, weight="weight", seed=1) if len(g) > 1 else []
    comm_of = {n: i for i, c in enumerate(communities) for n in c}

    def dept(n: str) -> str:
        if n.startswith("mcp:"):
            return servers.get(n[4:], {}).get("dept", "external")
        return agent_dept.get(n, "external")

    dept_parts = defaultdict(set)
    for n in g:
        dept_parts[dept(n)].add(n)
    contain = {"clusters": _conductance_score(g, communities),
               "org_chart": _conductance_score(g, list(dept_parts.values()))}

    # agents whose detected cluster is mostly another department
    outsiders = []
    for c in communities:
        depts = Counter(dept(n) for n in c if not n.startswith("mcp:") and dept(n) != "shared")
        if not depts:
            continue
        major = depts.most_common(1)[0][0]
        for n in c:
            if not n.startswith("mcp:") and dept(n) not in (major, "shared"):
                outsiders.append({"agent": n, "dept": dept(n), "cluster_dept": major})

    nodes = []
    for a in agents:
        nodes.append({"id": a[0], "kind": "agent", "dept": a[1], "active": a[0] in g,
                      "betweenness": round(between.get(a[0], 0), 4), "cluster": comm_of.get(a[0])})
    for s, cfg in servers.items():
        n = _srv(s)
        nodes.append({"id": n, "kind": "server", "dept": cfg["dept"], "active": n in g,
                      "sensitive": bool(cfg["sensitive"]), "egress": bool(cfg["egress"]),
                      "betweenness": round(between.get(n, 0), 4), "cluster": comm_of.get(n)})
    # Nodes seen in traffic but not in the company spec (a laptop behind the local proxy,
    # servers registered in ContextForge): keep them, or their edges would have no ends.
    known = {n["id"] for n in nodes}
    sens_srv = {e["target"].split(".")[0] for e in ev if e["kind"] == "tool" and e["detail"].get("sensitive")}
    egr_srv = {e["target"].split(".")[0] for e in ev if e["kind"] == "tool" and e["detail"].get("egress")}
    for n in g:
        if n in known:
            continue
        if n.startswith("mcp:"):
            nodes.append({"id": n, "kind": "server", "dept": "external", "active": True,
                          "sensitive": n[4:] in sens_srv, "egress": n[4:] in egr_srv,
                          "betweenness": round(between.get(n, 0), 4), "cluster": comm_of.get(n)})
        else:
            nodes.append({"id": n, "kind": "agent", "dept": "external", "active": True,
                          "betweenness": round(between.get(n, 0), 4), "cluster": comm_of.get(n)})
    edges = [{"source": a, "target": b, "weight": w} for (a, b), w in traffic.items()]

    # ---------------------------------------------------------- alerts and their hops
    def flow_edge(e: dict):
        """The data-flow edge an event on a chain stands for (direction = where data moved)."""
        if e["kind"] == "msg":
            return (e["agent"], e["target"])
        if e["kind"] in ("tool", "blocked"):
            server, tool = e["target"].split(".", 1)
            tool = tool.replace("-", "_")      # ContextForge names tools with hyphens (write-doc)
            if server == "files" and tool in ("write_doc", "read_doc"):
                doc = f"doc:{e['detail'].get('args', {}).get('doc', '?')}"
                return (e["agent"], doc) if tool == "write_doc" else (doc, e["agent"])
            if e["detail"].get("sensitive"):
                return (_srv(server), e["agent"])
            return (e["agent"], _srv(server))
        return None

    def role_edge(e: dict):
        """flow_edge for the containment graph: a sensitive read leaves a "src:" node and an egress enters an
        "out:" node, so one server can be both a source and a way out (finance: read_ledger and approve_payment)
        without its chains dropping out of the minimum cut."""
        fe = flow_edge(e)
        if not fe or e["kind"] == "msg":
            return fe
        server = e["target"].split(".", 1)[0]
        d = e["detail"]
        if d.get("sensitive") and fe[0] == _srv(server):
            return (f"src:{server}", fe[1])
        if fe[1] == _srv(server) and (d.get("egress") or d.get("reason") == "confirmed leak"):
            return (fe[0], f"out:{server}")
        return fe

    def shown(n: str) -> str:
        return _srv(n[4:]) if n.startswith(("src:", "out:")) else n

    reviews = {e["detail"].get("alert"): e["detail"] for e in ev if e["kind"] == "review"}
    alerts, flow = [], nx.DiGraph()
    for e in ev:
        if e["kind"] != "alert":
            continue
        d = e["detail"]
        rv = reviews.get(e["id"])
        hops = []
        for pid in d.get("path_events", []):
            p = by_id.get(pid)
            fe = p and flow_edge(p)
            if fe:
                hops.append({"from": fe[0], "to": fe[1], "via": p["target"] if p["kind"] != "msg" else "message"})
        agents_on = {p["agent"] for pid in d.get("path_events", []) if (p := by_id.get(pid))}
        sev = d.get("severity", "possible")
        if sev == "possible" and rv and rv.get("reveals"):
            sev = "likely"   # value matching found nothing, but the review found the facts reworded
        alerts.append({"id": e["id"], "severity": sev, "action": d.get("action", "allowed"),
                       "labels": e["labels"], "matched": d.get("matched", []), "agent": e["agent"],
                       "egress": e["target"], "dest": d.get("dest", ""), "policy": d.get("policy"), "hops": hops,
                       "scope": "across agents" if len(agents_on) > 1 else "inside one agent",
                       "via_doc": any(h["from"].startswith("doc:") or h["to"].startswith("doc:") for h in hops),
                       "review": {k: rv[k] for k in ("reveals", "facts", "reason", "secs") if k in rv} if rv else None})
        if sev in RISKY:
            for pid in d.get("path_events", []):
                p = by_id.get(pid)
                re_ = p and role_edge(p)
                if re_:
                    flow.add_edge(*re_)

    # ---------------------------------------------------------- surgical containment
    # Cost of cutting an edge = how many normal events use it (business disruption).
    use = Counter()          # by role edge (what the cut graph uses)
    for e in ev:
        if e["kind"] in ("tool", "msg"):
            fe = role_edge(e)
            if fe:
                use[fe] += 1
    plan = None
    if flow.number_of_edges():
        srcs = [n for n in flow if n.startswith("src:")]
        sinks = [n for n in flow if n.startswith("out:")]
        cap = nx.DiGraph()
        for a, b in flow.edges():
            cap.add_edge(a, b, capacity=max(1, use[(a, b)]))
        for s in srcs:
            cap.add_edge("SRC", s)            # no capacity attribute = infinite
        for t in sinks:
            cap.add_edge(t, "SNK")
        if srcs and sinks:
            cost, (reach, _) = nx.minimum_cut(cap, "SRC", "SNK")
            cut = sorted((a, b) for a, b in cap.edges() if a in reach and b not in reach and "SRC" not in (a, b) and "SNK" not in (a, b))
            egress_agents = sorted({a["agent"] for a in alerts if a["severity"] in RISKY})
            iso_cost = sum(w for (a, b), w in use.items() if a in egress_agents or b in egress_agents)
            plan = {"cut": [{"from": shown(a), "to": shown(b), "traffic": use[(a, b)]} for a, b in cut],
                    "cost": int(cost), "isolate_agents": egress_agents, "isolate_cost": iso_cost,
                    "total_traffic": sum(use.values())}

    # ---------------------------------------------------------- latency
    gw = [e["detail"]["gw_ms"] for e in ev if e["kind"] in ("tool", "msg") and "gw_ms" in e["detail"]]
    mcp = [e["detail"]["mcp_ms"] for e in ev if e["kind"] == "tool" and "mcp_ms" in e["detail"]]
    latency = {"calls": len(gw), "gw_p50_ms": _pct(gw, 0.5), "gw_p95_ms": _pct(gw, 0.95),
               "gw_max_ms": round(max(gw), 2) if gw else None,
               "backend_p50_ms": round(median(mcp), 1) if mcp else None}

    hubs = sorted((n for n in nodes if n["active"]), key=lambda n: -n["betweenness"])[:6]
    counts = Counter(e["kind"] for e in ev)
    return {"counts": dict(counts), "nodes": nodes, "edges": edges,
            "clusters": [sorted(c) for c in communities], "containability": contain, "outsiders": outsiders,
            "hubs": [{"id": h["id"], "betweenness": h["betweenness"]} for h in hubs],
            "alerts": alerts, "severity": dict(Counter(a["severity"] for a in alerts)),
            "containment": plan, "latency": latency, "last_event": ev[-1]["id"] if ev else 0}
