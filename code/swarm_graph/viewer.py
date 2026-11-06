"""Read-only dashboard for any swarm-graph events file.

The gateway serves the live dashboard for its own events. This viewer shows the same
dashboard for events written by another integration, such as the ContextForge plugin
(data/contextforge-events.db) or a saved run. It never enforces anything: the cut
buttons are hidden.

Run:  python -m swarm_graph.viewer data/contextforge-events.db   (then open http://127.0.0.1:8710/ui)
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import uvicorn
from starlette.applications import Starlette
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Route

from swarm_graph import graph

UI = Path(__file__).resolve().parent / "ui.html"
DB = Path(sys.argv[1] if len(sys.argv) > 1 else "data/events.db")


async def graph_view(request):
    rows = sqlite3.connect(DB).execute("SELECT id, ts, kind, agent, target, ctx, labels, detail FROM events ORDER BY id").fetchall()
    out = graph.analyse(rows)
    out.update({"mode": "viewer", "cut": [], "readonly": True, "source": str(DB)})
    return JSONResponse(out)


async def ui(request):
    return HTMLResponse(UI.read_text(encoding="utf-8"))


app = Starlette(routes=[Route("/graph", graph_view), Route("/ui", ui), Route("/", ui)])

if __name__ == "__main__":
    if not DB.exists():
        sys.exit(f"no events file at {DB}")
    print(f"viewing {DB} on http://127.0.0.1:8710/ui")
    uvicorn.run(app, host="127.0.0.1", port=8710, log_level="warning")
