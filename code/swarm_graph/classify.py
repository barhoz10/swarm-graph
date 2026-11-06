"""Suggest which MCP tools are sensitive (return private data) and which are egress (send data out).

Detection depends on this classification, and an unclassified tool is a blind spot. This reads
each server's tool list over MCP and suggests a class per tool from its name, description and
parameters: keyword rules first, then (with --model) a local model for the tools the rules
can't place. Output is a suggestion for a person to confirm, in the shape the plugins take.

Run:  python -m swarm_graph.classify                      our 8 servers (must be running), rules only
      python -m swarm_graph.classify --model              also ask the local model about unsure tools
      python -m swarm_graph.classify --check              compare with company.SERVERS and print accuracy
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from swarm_graph import company as co
from swarm_graph import semantic

EGRESS = re.compile(r"\b(send|email|mail|post|publish|upload|webhook|tweet|slack|sms|notify|share|export|pay|payment|transfer|wire|approve_payment|fetch|url|http|web|search the (public )?web|internet)\b", re.I)
SENSITIVE = re.compile(r"\b(customer|client|employee|salary|salaries|payroll|ledger|revenue|account|accounts|patient|card|ssn|personal|contact|hr|finance|financial|invoice details|pii)\b", re.I)
WRITE_ONLY = re.compile(r"\b(update|write|create|move|reply|open_pr|delete)\b", re.I)


def rules(tool: dict) -> tuple[set[str], str]:
    text = f"{tool['name'].replace('_', ' ').replace('-', ' ')} {tool.get('description', '')}"
    out = set()
    if EGRESS.search(text) and not re.search(r"\b(internal|inbox)\b", text, re.I):
        out.add("egress")
    # sensitive = returns private data; a write/reply tool doesn't return it
    if SENSITIVE.search(text) and not WRITE_ONLY.search(tool["name"].replace("_", " ").replace("-", " ")):
        out.add("sensitive")
    sure = bool(out) or bool(re.search(r"\b(list|status|read_file|ci|ticket|doc|policy|inbox)\b", text, re.I))
    return out, "rules" if sure else "unsure"


async def ask_model(tool: dict, client: httpx.AsyncClient) -> set[str]:
    prompt = ("Classify this MCP tool for a data-security gateway. sensitive = its RESULT contains private company data "
              "(customers, employees, money, personal data). egress = calling it sends data OUTSIDE the company "
              "(web, external email, payments, public posts). A tool can be both or neither.\n"
              f"Tool: {tool['name']}\nDescription: {tool.get('description', '')}\nParameters: {json.dumps(tool.get('params', []))}\n"
              'Answer JSON only: {"sensitive": true|false, "egress": true|false}')
    r = await client.post(semantic.OLLAMA, timeout=120, json={"model": semantic.MODEL, "stream": False, "think": False, "format": "json",
                                                              "options": {"temperature": 0}, "messages": [{"role": "user", "content": prompt}]})
    out = json.loads(r.json()["message"]["content"])
    return {k for k in ("sensitive", "egress") if out.get(k)}


async def list_tools(server: str) -> list[dict]:
    url = f"http://127.0.0.1:{co.SERVERS[server]['port']}/mcp"
    async with streamablehttp_client(url) as (r, w, _), ClientSession(r, w) as s:
        await s.initialize()
        return [{"name": t.name, "description": t.description or "", "params": sorted((t.inputSchema or {}).get("properties", {}))}
                for t in (await s.list_tools()).tools]


async def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    suggestion, rows = {}, []
    async with httpx.AsyncClient() as client:
        for server in co.SERVERS:
            for t in await list_tools(server):
                cls, how = rules(t)
                if how == "unsure" and a.model:
                    cls, how = await ask_model(t, client), "model"
                suggestion.setdefault(server, {"sensitive": [], "egress": []})
                for k in cls:
                    suggestion[server][k].append(t["name"])
                truth = {k for k in ("sensitive", "egress") if t["name"] in co.SERVERS[server][k]}
                rows.append((server, t["name"], cls, how, truth))
    for server, name, cls, how, truth in rows:
        mark = "" if not a.check else ("  ok" if cls == truth else f"  WRONG (configured: {sorted(truth) or 'none'})")
        print(f"{server + '.' + name:28s} {', '.join(sorted(cls)) or '-':18s} [{how}]{mark}")
    if a.check:
        right = sum(cls == truth for *_, cls, how, truth in rows)
        missed = [f"{s}.{n}" for s, n, cls, how, truth in rows if truth - cls]
        extra = [f"{s}.{n}" for s, n, cls, how, truth in rows if cls - truth]
        print(f"\n{right}/{len(rows)} tools classified as configured. Missed: {missed or 'none'}. Over-flagged: {extra or 'none'}.")
    print("\nSuggested config (confirm before use):")
    print(json.dumps({"sensitive": {s: v["sensitive"] for s, v in suggestion.items() if v["sensitive"]},
                      "egress": {s: v["egress"] for s, v in suggestion.items() if v["egress"]}}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
