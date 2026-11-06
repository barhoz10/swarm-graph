"""Summarise what the gateway saw: traffic, the graph, chain alerts and a containment plan.

Run:  python -m swarm_graph.report
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from swarm_graph import graph

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "events.db"


def main() -> None:
    db = sqlite3.connect(DB_PATH)
    rows = db.execute("SELECT id, ts, kind, agent, target, ctx, labels, detail FROM events ORDER BY id").fetchall()
    g = graph.analyse(rows)
    active = [n for n in g["nodes"] if n["active"]]
    print("Events:", g["counts"])
    print(f"Active: {sum(n['kind'] == 'agent' for n in active)} agents, {sum(n['kind'] == 'server' for n in active)} MCP servers, {len(g['edges'])} edges")

    print("\nHubs (betweenness):", ", ".join(f"{h['id']} {h['betweenness']:.2f}" for h in g["hubs"]))
    c = g["containability"]
    print(f"Containability: detected clusters {c['clusters']} vs org chart {c['org_chart']}")
    for o in g["outsiders"]:
        print(f"  outsider: {o['agent']} ({o['dept']}) works inside the {o['cluster_dept']} cluster")

    print(f"\nChain alerts: {len(g['alerts'])}  by severity: {g['severity']}")
    for a in g["alerts"][-12:]:
        tag = f"{a['severity'].upper()}{' / BLOCKED' if a['action'] == 'blocked' else (' / ' + a['policy']) if a.get('policy') else ''}"
        print(f"  #{a['id']} {tag} [{','.join(a['labels'])}] {a['scope']}{' (through a shared document)' if a['via_doc'] else ''}")
        for h in a["hops"]:
            print(f"      {h['from']} -> {h['to']}  ({h['via']})")
        if a["matched"]:
            print(f"      private values in payload: {', '.join(a['matched'][:5])}")
        if a.get("review"):
            r = a["review"]
            print(f"      review ({r.get('secs')}s): {'REVEALS ' + ', '.join(r.get('facts', [])) if r.get('reveals') else 'nothing revealed'}: {r.get('reason', '')}")

    p = g["containment"]
    if p:
        print("\nSurgical containment (minimum cut over risky chains):")
        for e in p["cut"]:
            print(f"  cut {e['from']} -> {e['to']}  (stops {e['traffic']} normal events)")
        print(f"  cost: {p['cost']} of {p['total_traffic']} events. Isolating {', '.join(p['isolate_agents'])} instead: {p['isolate_cost']}")

    lat = g["latency"]
    if lat["calls"]:
        print(f"\nGateway overhead over {lat['calls']} calls: p50 {lat['gw_p50_ms']} ms, p95 {lat['gw_p95_ms']} ms, max {lat['gw_max_ms']} ms"
              f" (backend MCP call p50 {lat['backend_p50_ms']} ms)")


if __name__ == "__main__":
    main()
