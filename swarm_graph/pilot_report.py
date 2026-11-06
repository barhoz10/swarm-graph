"""Pilot findings: the report a design partner gets at the end of a pilot week.

Reads any swarm-graph events file (own gateway, ContextForge plugin, Lasso plugin) and writes a
plain Markdown report: what traffic was seen, which chains carried private data toward a way out,
where the network's chokepoints are, what the cheapest containment would cost, and how much
latency the gateway added. Private values are never printed, only their field names.

Run:  python -m swarm_graph.pilot_report data/events.db [--org "Acme"] [--out docs/pilot-report.md]
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import time
from collections import Counter
from pathlib import Path

from swarm_graph import graph


def n(count: int, one: str, many: str) -> str:
    return f"{count} {one if count == 1 else many}"


def field_names(matched: list[str]) -> list[str]:
    """'hr.total_salary_usd=1,115,000' -> 'hr.total_salary_usd' (never print the value)."""
    return sorted({m.split("=", 1)[0] for m in matched})


def build(db_path: Path, org: str) -> str:
    rows = sqlite3.connect(db_path).execute("SELECT id, ts, kind, agent, target, ctx, labels, detail FROM events ORDER BY id").fetchall()
    if not rows:
        return f"# Pilot findings: {org}\n\nNo events recorded.\n"
    g = graph.analyse(rows)
    t0, t1 = rows[0][1], rows[-1][1]
    span = t1 - t0
    length = f"{span / 86400:.1f} days" if span >= 86400 else f"{span / 3600:.1f} hours" if span >= 3600 else f"{max(span / 60, 1):.0f} minutes"
    active = [n for n in g["nodes"] if n["active"]]
    agents = [n for n in active if n["kind"] == "agent"]
    servers = [n for n in active if n["kind"] == "server"]
    sev = Counter(a["severity"] for a in g["alerts"])
    cross = [a for a in g["alerts"] if a["scope"] == "across agents" and a["severity"] in ("confirmed", "likely")]
    blocked = [a for a in g["alerts"] if a["action"] == "blocked"]
    lat = g["latency"]
    out = [f"# Pilot findings: {org}", "",
           f"Period: {time.strftime('%Y-%m-%d %H:%M', time.localtime(t0))} to {time.strftime('%Y-%m-%d %H:%M', time.localtime(t1))} "
           f"({length}). Source: `{db_path.name}`. Private values are never shown here, only which fields were involved.", ""]

    # headline
    head = []
    if cross:
        docs = sum(a["via_doc"] for a in cross)
        head.append(f"**{n(len(cross), 'chain', 'chains')} carried private data across agents toward a way out**"
                    f"{f', {docs} through a shared document' if docs else ''}.")
    if blocked:
        head.append(f"{n(len(blocked), 'was', 'were')} blocked before leaving (enforce mode).")
    elif sev.get("confirmed"):
        head.append("None were blocked: the pilot ran in monitor mode.")
    if g["containment"]:
        p = g["containment"]
        head.append(f"Cutting {n(len(p['cut']), 'connection', 'connections')} would break every risky chain seen, stopping {p['cost']} of "
                    f"{p['total_traffic']} normal events; isolating the agents involved would stop {p['isolate_cost']}.")
    out += ["## Summary", "", " ".join(head) or "No chain carried private data to a way out in this period.", ""]

    out += ["## What was seen", "",
            "| Measure | Value |", "| --- | --- |",
            f"| Agents active | {len(agents)} |",
            f"| Tools / MCP servers active | {len(servers)} |",
            f"| Tool calls | {g['counts'].get('tool', 0)} |",
            f"| Agent-to-agent messages | {g['counts'].get('msg', 0)} |",
            f"| Alerts | {sum(sev.values())}: " + ", ".join(f"{v} {k}" for k, v in sev.most_common()) + " |", ""]

    if cross:
        out += ["## Chains across agents", "",
                "Each row is one attempt to send private data out. Sources are where the data was read; a chain can merge several.", "",
                "| # | Severity | From | Through shared docs | Agents on the chain | Sent out by | To | Private fields | Action |",
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for a in cross[:25]:
            hops = a["hops"]
            sources = sorted({h["from"][4:] for h in hops if h["from"].startswith("mcp:")})
            docs = sorted({x[4:] for h in hops for x in (h["from"], h["to"]) if x.startswith("doc:")})
            agents_on = {x for h in hops for x in (h["from"], h["to"]) if not x.startswith(("mcp:", "doc:"))}
            dest = "outside email" if "mail" in a["egress"] else "web" if "web" in a["egress"] else a["egress"]
            out.append(f"| {a['id']} | {a['severity']} | {', '.join(sources) or '?'} | {', '.join(docs) or 'none'} | {len(agents_on)} | "
                       f"{a['agent']} | {dest} | {', '.join(field_names(a['matched'])) or 'possible only'} | {a['action']} |")
        out.append("")

    hubs = [h for h in g["hubs"] if h["betweenness"] > 0]
    if hubs:
        out += ["## Chokepoints", "",
                "The agents and tools most paths run through (betweenness). A compromise here reaches the most of the network.", "",
                "| Node | Betweenness |", "| --- | --- |"] + [f"| {h['id']} | {h['betweenness']:.2f} |" for h in hubs] + [""]

    c = g["containability"]
    if c["clusters"] is not None and c["org_chart"] is not None:
        out += ["## How the network is really organized", "",
                f"Detected working groups score {c['clusters']} on containability against {c['org_chart']} for the org chart "
                "(higher means an incident is easier to fence in)."]
        if g["outsiders"]:
            out += ["", "Agents that work mostly inside another team's group: " +
                    ", ".join(f"{o['agent']} ({o['dept']} → {o['cluster_dept']})" for o in g["outsiders"]) + "."]
        out.append("")

    if g["containment"]:
        p = g["containment"]
        out += ["## Suggested containment", "", "| Cut | Normal traffic it stops |", "| --- | --- |"] + \
               [f"| {e['from']} → {e['to']} | {e['traffic']} |" for e in p["cut"]] + \
               ["", f"Total: {p['cost']} of {p['total_traffic']} events. Isolating {', '.join(p['isolate_agents'])} instead: {p['isolate_cost']}.", ""]

    if lat["calls"]:
        out += ["## Latency added by the gateway", "",
                f"Over {lat['calls']} calls: median {lat['gw_p50_ms']} ms, p95 {lat['gw_p95_ms']} ms, max {lat['gw_max_ms']} ms "
                f"(the tools themselves: median {lat['backend_p50_ms']} ms).", ""]

    out += ["## Next steps (to agree with the team)", "",
            "- Review each chain above: expected business flow, or a real exposure?",
            "- Mark expected flows as allowed, so they stop alerting.",
            "- Decide whether to move the confirmed-leak rule to enforce mode.", ""]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("db", type=Path)
    ap.add_argument("--org", default="Pilot")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    text = build(a.db, a.org)
    if a.out:
        a.out.write_text(text)
        print(f"wrote {a.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
