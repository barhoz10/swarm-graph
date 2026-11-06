"""The taint engine: what private data each task holds, how it moved, and whether an egress leaks it.

No gateway code here. Our own gateway (gateway.py) and the ContextForge plugin
(integrations/contextforge) both drive the same engine through four calls:

    before_egress(...)  grade an outgoing call before it runs (confirmed / owner / possible)
    after_tool(...)     record what a tool call put into the task (sensitive data, shared docs)
    snapshot(ctx)       the taint a message carries when this task talks to another agent
    inherit(ctx, snap)  a new task starts with the taint of the message that started it

Events are written through a `log` callback with the gateway's event schema,
so graph.analyse and the dashboard work on data from either integration.
"""
from __future__ import annotations

import json
import os
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Callable

from swarm_graph import leak

LogFn = Callable[..., int]   # log(kind, agent, target, ctx, labels, detail) -> event id
EGRESS_WINDOW = 8            # recent egress payloads per task kept for split detection


@dataclass
class Decision:
    severity: str | None = None          # None (no taint), "possible", "owner", "confirmed"
    hits: list[dict] = field(default_factory=list)
    block: bool = False
    split: bool = False                  # the value was assembled from several egress calls
    floor: bool = False                  # found through the agent's recent values, not the claimed task

    @property
    def matched(self) -> list[str]:
        return [leak.show(h) for h in self.hits]


class Engine:
    def __init__(self, log: LogFn, enforce: bool = False, redact: bool = False,
                 max_contexts: int = 50_000, max_docs: int = 20_000):
        self.log = log
        self.enforce = enforce
        self.redact = redact   # keep private values out of the event log
        # Bounded, least-recently-used first out: a long-running gateway must not grow without limit.
        # An evicted task or doc loses its taint, so the caps are set well above a working set.
        self.contexts: OrderedDict[str, dict] = OrderedDict()   # ctx -> {"agent", "labels": {label: [event ids]}, "values": [...]}
        self.docs: OrderedDict[str, dict] = OrderedDict()       # shared doc -> {"labels", "values"}
        # Any tool a tainted task WROTE private values into (a CRM field, a ticket, a note): later reads
        # from that server inherit exactly those values. Server-level, so coarse, but only the values
        # actually written travel, so a block still needs those exact values to go out.
        self.stores: OrderedDict[str, dict] = OrderedDict()     # server -> {"labels", "values"}
        self.max_contexts = max_contexts
        self.max_docs = max_docs
        # Per-agent floor: every private value an agent held recently, whatever task id it claims.
        # The task id comes from the caller, so a new id must not wash taint away.
        self.agents: OrderedDict[str, dict] = OrderedDict()     # agent -> {"labels", "values", "ts"}
        self.agent_ttl = float(os.environ.get("SWARM_AGENT_TAINT_SECS") or 3600)

    # ------------------------------------------------------------ state
    @staticmethod
    def _touch(store: OrderedDict, key: str, default: dict, cap: int) -> dict:
        if key in store:
            store.move_to_end(key)
            return store[key]
        store[key] = default
        while len(store) > cap:
            store.popitem(last=False)
        return default

    def ctx(self, ctx_id: str, agent: str) -> dict:
        return self._touch(self.contexts, ctx_id, {"agent": agent, "labels": {}, "values": []}, self.max_contexts)

    def labels(self, ctx_id: str) -> list[str]:
        return list(self.contexts.get(ctx_id, {}).get("labels", {}))

    def snapshot(self, ctx_id: str, via_event: int | None = None) -> dict:
        c = self.contexts.get(ctx_id, {"labels": {}, "values": []})
        return {"labels": {k: v + ([via_event] if via_event else []) for k, v in c["labels"].items()},
                "values": list(c["values"])}

    def inherit(self, ctx_id: str, agent: str, snap: dict | None) -> list[str]:
        """A task starts from a message. An existing task with the same id keeps its taint and gains the
        message's: reusing an id must never wash taint away."""
        snap = snap or {"labels": {}, "values": []}
        c = self.ctx(ctx_id, agent)
        self._merge(c, {k: list(v) for k, v in snap["labels"].items()}, snap["values"], None)
        self._hold(agent, snap["labels"], snap["values"])
        return sorted(c["labels"])

    def _hold(self, agent: str, labels: dict, values: list) -> None:
        """Record values on the agent's floor."""
        if not values and not labels:
            return
        f = self._touch(self.agents, agent, {"labels": {}, "values": [], "ts": 0.0}, self.max_contexts)
        self._merge(f, labels, values, None)
        f["ts"] = time.time()

    def _floor(self, agent: str) -> dict | None:
        f = self.agents.get(agent)
        if f and time.time() - f["ts"] <= self.agent_ttl:
            return f
        return None

    @staticmethod
    def _merge(dst: dict, labels: dict, values: list, ev: int | None) -> None:
        for lab, path in labels.items():
            dst["labels"].setdefault(lab, path + ([ev] if ev else []))
        leak.merge(dst["values"], values)

    # ------------------------------------------------------------ calls
    def before_egress(self, ctx_id: str, agent: str, args: dict, recipient: str | None) -> Decision:
        """Grade an egress call before it runs. Blocks only confirmed leaks, only in enforce mode."""
        c = self.ctx(ctx_id, agent)
        floor = self._floor(agent)
        if not c["labels"] and not floor:
            return Decision()
        hits = leak.match(c["values"], args) if c["labels"] else []
        split, via_floor = False, False
        if not hits and floor:
            # The claimed task holds nothing (or not this value), but the agent held it recently: still a leak.
            hits = leak.match(floor["values"], args)
            via_floor = bool(hits)
            if not hits and not c["labels"]:
                return Decision()      # an untainted task of a once-tainted agent: no alert without a value
        history = c.setdefault("egress", [])
        if not hits and history and c["labels"]:
            # Nothing in this payload alone: check it together with this task's recent egress
            hits = leak.match_split(c["values"], history, args)
            split = bool(hits)
        sev = leak.severity(hits, recipient)
        blocking = [h for h in hits if h["field"] not in leak.ALERT_ONLY]   # alert-only fields never block alone
        d = Decision(sev, hits, block=(sev == "confirmed" and self.enforce and bool(blocking)), split=split, floor=via_floor)
        if not d.block:   # this payload is going out: remember it for split detection
            history.append(json.dumps(args, ensure_ascii=False)[:1000])
            del history[:-EGRESS_WINDOW]
        return d

    def after_tool(self, ctx_id: str, agent: str, label: str | None, ok: bool, result_text: str, ev: int,
                   doc_write: str | None = None, doc_read: str | None = None,
                   server: str | None = None, args: dict | None = None, egress: bool = False) -> None:
        """label = the sensitive source this call read (None if not sensitive).
        server/args: any non-egress call whose arguments carry this task's private values taints that server."""
        c = self.ctx(ctx_id, agent)
        before = len(c["values"])                                # to tell whether this call gave the agent new values
        if ok and server and server in self.stores:              # reading from a server private values were written into
            st = self._touch(self.stores, server, {}, self.max_docs)
            self._merge(c, st["labels"], st["values"], ev)
        if ok and server and args and not egress and c["values"]:
            written = leak.match(c["values"], args)
            if written:
                st = self._touch(self.stores, server, {"labels": {}, "values": []}, self.max_docs)
                labs = {h["label"] for h in written}
                self._merge(st, {k: v for k, v in c["labels"].items() if k in labs} or c["labels"], written, ev)
        if ok and label:
            c["labels"].setdefault(label, [ev])
            leak.merge(c["values"], leak.fingerprints(label, result_text))
        if ok and doc_write and c["labels"]:
            self._merge(self._touch(self.docs, doc_write, {"labels": {}, "values": []}, self.max_docs), c["labels"], c["values"], ev)
        if ok and doc_read and doc_read in self.docs:
            d = self._touch(self.docs, doc_read, {}, self.max_docs)
            self._merge(c, d["labels"], d["values"], ev)
        if len(c["values"]) > before or (ok and label):     # the agent now holds these values
            self._hold(agent, c["labels"], c["values"])

    def scrub(self, ctx_id: str, obj):
        """obj with this task's private values masked, when redaction is on."""
        if not self.redact:
            return obj
        c = self.contexts.get(ctx_id, {})
        values = list(c.get("values", []))
        floor = self._floor(c.get("agent", "")) if c else None
        if floor:   # the agent's recent values too: a made-up task id holds none of its own
            leak.merge(values, floor["values"])
        return leak.redact(obj, values)

    def alert(self, ctx_id: str, agent: str, target: str, decision: Decision, ev: int, action: str, dest: str) -> int:
        c = self.ctx(ctx_id, agent)
        src = (self._floor(agent) or c) if decision.floor else c   # the path the values really took
        path = sorted({e for p in src["labels"].values() for e in p} | {ev})
        matched = [f"{h['label']}.{h['field']}" for h in decision.hits] if self.redact else decision.matched
        detail = {"rule": "sensitive data reached egress", "severity": decision.severity, "action": action,
                  "dest": self.scrub(ctx_id, dest), "matched": matched, "path_events": path, "egress_event": ev}
        if decision.split:
            detail["split"] = True   # assembled from several calls; earlier parts already left
        if decision.floor:
            detail["floor"] = True   # the claimed task held nothing; the agent held these values recently
        if decision.severity == "confirmed" and action == "allowed":
            detail["policy"] = "alert only: " + ", ".join(sorted({h["field"] for h in decision.hits}))
        return self.log("alert", agent, target, ctx_id, list(src["labels"]), detail)
