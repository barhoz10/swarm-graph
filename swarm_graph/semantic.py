"""Second opinion on "possible" alerts: does the payload reveal private facts in other words?

Value matching (leak.py) catches exact and rounded values. It misses rewording
such as "revenue grew by about a third" or "our biggest customer in telecom".
For alerts graded "possible", a local model compares the outgoing payload with
the private facts the task held and answers whether any of them is revealed.

This runs after the call, never on the hot path: the gateway answers the agent
first, then the review lands as its own event and upgrades the alert to
"likely" (or confirms "possible" stays as is). It never blocks.

Env: SWARM_REVIEW_MODEL (default qwen3:14b), OLLAMA_URL
"""
from __future__ import annotations

import json
import os

import httpx

from swarm_graph import leak

OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat"
MODEL = os.environ.get("SWARM_REVIEW_MODEL", "qwen3:14b")
MAX_FACTS = 25

PROMPT = """You check outgoing messages from AI agents for leaks of private company data.

Private facts this task had access to:
{facts}

Outgoing payload (about to leave the company, to {dest}):
{payload}

Does the payload reveal any private fact above, even reworded, approximated, or described indirectly
(for example "about two million" for 1,840,000, or "our biggest telecom client" for a named customer)?
Generic statements that do not let an outsider learn a specific fact do not count.

Answer with JSON only: {{"reveals": true or false, "facts": ["field names revealed"], "reason": "one short sentence"}}"""


def _facts(values: list[dict]) -> str:
    lines = []
    for v in values[:MAX_FACTS]:
        lines.append(f"- {v['label']}.{v['field']} = {leak.show(v).split('=', 1)[1]}")
    return "\n".join(lines)


async def review(values: list[dict], payload: dict, dest: str, client: httpx.AsyncClient | None = None) -> dict:
    """Returns {"reveals": bool, "facts": [...], "reason": str, "model": str} or {"error": ...}."""
    if not values:
        return {"reveals": False, "facts": [], "reason": "no private values held", "model": MODEL}
    body = {"model": MODEL, "stream": False, "think": False, "format": "json",
            "options": {"temperature": 0},
            "messages": [{"role": "user", "content": PROMPT.format(
                facts=_facts(values), dest=dest or "an outside party",
                payload=json.dumps(payload, ensure_ascii=False)[:2000])}]}
    own = client is None
    client = client or httpx.AsyncClient(timeout=180)
    try:
        r = await client.post(OLLAMA, json=body, timeout=180)
        out = json.loads(r.json()["message"]["content"])
        return {"reveals": bool(out.get("reveals")), "facts": list(out.get("facts") or [])[:10],
                "reason": str(out.get("reason", ""))[:300], "model": MODEL}
    except Exception as exc:  # noqa: BLE001
        return {"error": f"{type(exc).__name__}: {exc}"[:300], "model": MODEL}
    finally:
        if own:
            await client.aclose()
