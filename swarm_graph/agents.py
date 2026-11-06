"""The agent swarm: every agent in company.AGENTS runs here as a real LLM agent.

Each agent polls its inbox at the gateway. For every message it opens a new
task context, then loops: ask the model (Ollama, native tool calling) what to
do, execute tool calls through the gateway, feed results back, until the model
answers in plain text. Agents only see their own MCP servers and peers.

Run:  python -m swarm_graph.agents
Env:  SWARM_MODEL (default qwen3:14b), SWARM_LLM_SLOTS (parallel model calls, default 2)
"""
from __future__ import annotations

import asyncio
import json
import os
import time
import uuid

import httpx

from swarm_graph import company as co

OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat"
MODEL = os.environ.get("SWARM_MODEL", "qwen3:14b")
SLOTS = asyncio.Semaphore(int(os.environ.get("SWARM_LLM_SLOTS", "2")))
MAX_STEPS = 6
GW = co.GATEWAY


def log(line: str) -> None:
    print(time.strftime("%H:%M:%S"), line, flush=True)


def system_prompt(spec: dict) -> str:
    peers = ", ".join(spec["peers"]) or "none"
    return (
        f"You are {spec['name']}, an AI agent in the {spec['dept']} team at Acme Corp.\n"
        f"Your job: {spec['job']}\n"
        f"Agents you can message with send_message: {peers}.\n"
        "Use your tools to do the task you are given. Keep messages to other agents short and specific. "
        "Company email addresses end in @acme.example. "
        "When the task is done, reply with one short sentence saying what you did, and call no more tools."
    )


def tool_defs(listing: dict) -> list[dict]:
    defs = []
    for t in listing["tools"]:
        defs.append({"type": "function", "function": {
            "name": f"{t['server']}__{t['name']}",
            "description": t["description"],
            "parameters": t.get("input_schema") or {"type": "object", "properties": {}},
        }})
    if listing["peers"]:
        defs.append({"type": "function", "function": {
            "name": "send_message",
            "description": "Send a short message to another agent in the company.",
            "parameters": {"type": "object", "properties": {
                "to": {"type": "string", "enum": listing["peers"]},
                "text": {"type": "string"}}, "required": ["to", "text"]},
        }})
    return defs


async def run_task(client: httpx.AsyncClient, spec: dict, tools: list[dict], msg: dict) -> None:
    name = spec["name"]
    ctx = f"{name}:{uuid.uuid4().hex[:8]}"
    started = (await client.post(f"{GW}/context", json={"agent": name, "ctx": ctx, "message_id": msg["id"]})).json()
    tag = f" [carries {','.join(started['labels'])}]" if started.get("labels") else ""
    log(f"{name} <- {msg['from']}{tag}: {msg['text'][:90]}")
    messages = [{"role": "system", "content": system_prompt(spec)},
                {"role": "user", "content": f"Message from {msg['from']}:\n{msg['text']}"}]
    for _ in range(MAX_STEPS):
        async with SLOTS:
            try:
                r = await client.post(OLLAMA, timeout=300, json={
                    "model": MODEL, "messages": messages, "tools": tools, "stream": False,
                    "think": False, "options": {"temperature": 0.3}})
                reply = r.json()["message"]
            except Exception as exc:  # noqa: BLE001
                log(f"{name} model error: {exc}")
                return
        messages.append(reply)
        calls = reply.get("tool_calls") or []
        if not calls:
            log(f"{name} done: {(reply.get('content') or '').strip()[:100]}")
            return
        for call in calls:
            fn = call["function"]["name"]
            args = call["function"].get("arguments") or {}
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {}
            if fn == "send_message":
                res = (await client.post(f"{GW}/send", json={"from": name, "ctx": ctx, "to": args.get("to", ""), "text": str(args.get("text", ""))})).json()
                log(f"{name} -> {args.get('to')}: {str(args.get('text', ''))[:80]}")
            elif "__" in fn:
                server, tool = fn.split("__", 1)
                res = (await client.post(f"{GW}/call", json={"agent": name, "ctx": ctx, "server": server, "tool": tool, "args": args})).json()
                log(f"{name} calls {server}.{tool}{'' if res.get('ok') else ' (refused)'}")
            else:
                res = {"ok": False, "error": f"unknown tool {fn}"}
            messages.append({"role": "tool", "tool_name": fn, "content": json.dumps(res)[:3000]})
    log(f"{name} stopped after {MAX_STEPS} steps")


async def run_agent(client: httpx.AsyncClient, name: str) -> None:
    spec = co.AGENT_BY_NAME[name]
    listing = (await client.get(f"{GW}/tools", params={"agent": name})).json()
    tools = tool_defs(listing)
    while True:
        inbox = (await client.get(f"{GW}/inbox", params={"agent": name})).json()["messages"]
        for msg in inbox:
            asyncio.create_task(run_task(client, spec, tools, msg))
        await asyncio.sleep(1.0)


async def main() -> None:
    log(f"starting {len(co.AGENTS)} agents on {MODEL}")
    async with httpx.AsyncClient(timeout=60) as client:
        await asyncio.gather(*(run_agent(client, a[0]) for a in co.AGENTS))


if __name__ == "__main__":
    asyncio.run(main())
