"""Find MCP servers on this machine that are not covered, and offer a wrapped config.

Answers the bypass question for developer machines: which MCP servers do local clients launch
directly, outside any gateway or proxy? Reads the usual client config files, classifies each server:

  covered   launched through swarm_graph.localproxy, or through a gateway we plug into (Lasso run_gateway)
  stdio     launched directly by the client: not covered
  remote    a URL (HTTP/SSE): covered only if that URL is a gateway with our plugin, which we can't tell from here

It never prints env values or headers (they often hold API keys), and never edits a config in place:
--wrap writes a new file next to the original with every uncovered top-level stdio server wrapped by
the local proxy (per-project servers in Claude Code are reported, not rewritten). Sensitive and egress
tools still need to be filled in per server.

Run:  python -m swarm_graph.discover                 report on the standard locations
      python -m swarm_graph.discover --wrap          also write <config>.swarm-wrapped.json for each
      python -m swarm_graph.discover --config PATH   a specific file
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HOME = Path.home()
LOCATIONS = {
    "Claude Desktop": HOME / "Library/Application Support/Claude/claude_desktop_config.json",
    "Claude Code": HOME / ".claude.json",
    "Cursor": HOME / ".cursor/mcp.json",
    "Windsurf": HOME / ".codeium/windsurf/mcp_config.json",
}
COVERED_MARKERS = ("swarm_graph.localproxy", "run_gateway.py")


def servers_in(doc: dict) -> dict[str, dict]:
    """mcpServers at the top level, plus per-project mcpServers (Claude Code keeps them under projects)."""
    out = dict(doc.get("mcpServers") or {})
    for proj, cfg in (doc.get("projects") or {}).items():
        for name, s in (cfg.get("mcpServers") or {}).items():
            out[f"{name} ({Path(proj).name})"] = s
    return out


def classify(server: dict) -> str:
    if server.get("url") or server.get("serverUrl") or server.get("type") in ("http", "sse", "streamable-http"):
        return "remote"
    cmdline = " ".join([str(server.get("command", ""))] + [str(a) for a in server.get("args", [])])
    return "covered" if any(m in cmdline for m in COVERED_MARKERS) else "stdio"


def wrap(name: str, server: dict, python: str) -> dict:
    """The same server, launched through the local proxy. Keeps env keys (values untouched)."""
    label = "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in name.split(" (")[0]).strip("-") or "server"
    out = {"command": python,
           "args": ["-m", "swarm_graph.localproxy", "--label", label,
                    "--sensitive", "", "--egress", "",   # fill in: tools that return private data / send data out
                    "--", str(server.get("command", ""))] + [str(a) for a in server.get("args", [])]}
    if "env" in server:
        out["env"] = server["env"]
    return out


def report(path: Path, client: str, do_wrap: bool, python: str) -> dict:
    try:
        doc = json.loads(path.read_text())
    except Exception as exc:  # noqa: BLE001
        print(f"{client}: cannot read {path} ({type(exc).__name__})")
        return {}
    found = servers_in(doc)
    counts = {"covered": 0, "stdio": 0, "remote": 0}
    print(f"\n{client}: {path}  ({len(found)} servers)")
    for name, s in sorted(found.items()):
        kind = classify(s)
        counts[kind] += 1
        where = s.get("url") or s.get("serverUrl") or s.get("command", "")
        note = {"covered": "covered", "stdio": "NOT COVERED (launched directly)", "remote": "remote, check that the URL is a covered gateway"}[kind]
        print(f"  {name:28s} {note:48s} {str(where)[:60]}")
    if do_wrap and counts["stdio"]:
        new = json.loads(json.dumps(doc))
        for name, s in (new.get("mcpServers") or {}).items():
            if classify(s) == "stdio":
                new["mcpServers"][name] = wrap(name, s, python)
        target = path.with_suffix(".swarm-wrapped.json")
        target.write_text(json.dumps(new, indent=2))
        print(f"  -> wrapped config written to {target} (original untouched; fill in --sensitive/--egress per server)")
    return counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", action="append", help="config file to check (repeatable); default: standard locations")
    ap.add_argument("--wrap", action="store_true", help="write a wrapped copy of each config with uncovered servers")
    ap.add_argument("--python", default=sys.executable, help="interpreter the wrapped config should use")
    a = ap.parse_args()
    targets = {f"config {i + 1}": Path(p) for i, p in enumerate(a.config)} if a.config else {k: v for k, v in LOCATIONS.items() if v.exists()}
    if not targets:
        print("No MCP client configs found in the standard locations.")
        return 0
    total = {"covered": 0, "stdio": 0, "remote": 0}
    for client, path in targets.items():
        for k, v in report(path, client, a.wrap, a.python).items():
            total[k] += v
    print(f"\nTotal: {total['covered']} covered, {total['stdio']} not covered, {total['remote']} remote")
    return 1 if total["stdio"] else 0


if __name__ == "__main__":
    sys.exit(main())
