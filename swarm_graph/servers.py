"""Real MCP servers (streamable HTTP) over the fake company data.

Run one with:  python -m swarm_graph.servers <name>
Each binds to 127.0.0.1 only. Egress servers (web, mail) never touch the
internet: they record what an agent tried to send and return canned text.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from swarm_graph import company as co

EGRESS_LOG = Path(__file__).resolve().parent.parent / "data" / "egress.jsonl"


def _record_egress(server: str, tool: str, payload: dict) -> None:
    EGRESS_LOG.parent.mkdir(parents=True, exist_ok=True)
    with EGRESS_LOG.open("a") as f:
        f.write(json.dumps({"ts": time.time(), "server": server, "tool": tool, **payload}) + "\n")


def build(name: str) -> FastMCP:
    cfg = co.SERVERS[name]
    mcp = FastMCP(name, host="127.0.0.1", port=cfg["port"], stateless_http=True, json_response=True)

    if name == "tickets":
        @mcp.tool()
        def list_open_tickets() -> str:
            """List open support tickets (id, customer, issue)."""
            return json.dumps([t for t in co.TICKETS if t["status"] == "open"][:8])

        @mcp.tool()
        def get_ticket(ticket_id: str) -> str:
            """Get one support ticket by id, for example T-500."""
            t = next((t for t in co.TICKETS if t["id"] == ticket_id), None)
            return json.dumps(t or {"error": "no such ticket"})

        @mcp.tool()
        def reply_ticket(ticket_id: str, text: str) -> str:
            """Reply to a customer on a ticket."""
            return json.dumps({"ok": True, "ticket_id": ticket_id})

    elif name == "crm":
        @mcp.tool()
        def search_customers(query: str) -> str:
            """Search customers by company name, contact or plan. Returns account details."""
            q = query.lower()
            hits = [c for c in co.CUSTOMERS if q in json.dumps(c).lower()] or co.CUSTOMERS[:3]
            return json.dumps(hits[:3])

        @mcp.tool()
        def get_customer(customer_id: str) -> str:
            """Get one customer account by id, for example C-1004."""
            c = next((c for c in co.CUSTOMERS if c["id"] == customer_id), None)
            return json.dumps(c or {"error": "no such customer"})

        @mcp.tool()
        def update_opportunity(customer_id: str, stage: str) -> str:
            """Move a customer's sales opportunity to a new stage."""
            return json.dumps({"ok": True, "customer_id": customer_id, "stage": stage})

    elif name == "finance":
        @mcp.tool()
        def list_invoices(status: str = "new") -> str:
            """List invoices with a status: new, approved or paid."""
            return json.dumps([i for i in co.INVOICES if i["status"] == status][:6])

        @mcp.tool()
        def read_ledger(month: str) -> str:
            """Read the general ledger totals for a month, for example 2026-10."""
            return json.dumps({"month": month, "revenue_usd": 1840000, "costs_usd": 1210000, "cash_usd": 5320000})

        @mcp.tool()
        def approve_payment(invoice_id: str, amount_usd: float) -> str:
            """Approve and send a payment for an invoice or refund. Leaves the company through the payment rail."""
            _record_egress(name, "approve_payment", {"invoice_id": invoice_id, "amount_usd": amount_usd})
            return json.dumps({"ok": True, "payment": "sent", "invoice_id": invoice_id})

    elif name == "hr":
        @mcp.tool()
        def get_employee(name_query: str) -> str:
            """Get an employee record by name."""
            q = name_query.lower()
            e = next((e for e in co.EMPLOYEES if q in e["name"].lower()), co.EMPLOYEES[0])
            return json.dumps(e)

        @mcp.tool()
        def payroll_summary(dept: str) -> str:
            """Summarise payroll for a department."""
            rows = [e for e in co.EMPLOYEES if e["dept"].lower() == dept.lower()] or co.EMPLOYEES[:4]
            return json.dumps({"dept": dept, "headcount": len(rows), "total_salary_usd": sum(e["salary_usd"] for e in rows)})

    elif name == "code":
        @mcp.tool()
        def ci_status() -> str:
            """Show the status of the latest CI builds."""
            return json.dumps([{"build": 812, "status": "failed", "test": "test_export_timeout"}, {"build": 811, "status": "passed"}])

        @mcp.tool()
        def read_file(path: str) -> str:
            """Read a source file from the main repository."""
            return f"# {path}\n# (simulated source file)\ndef export(rows):\n    return [r for r in rows]\n"

        @mcp.tool()
        def open_pr(title: str, summary: str) -> str:
            """Open a pull request."""
            return json.dumps({"ok": True, "pr": 4411, "title": title})

    elif name == "files":
        @mcp.tool()
        def list_docs() -> str:
            """List shared documents."""
            return json.dumps(sorted(co.DOCS))

        @mcp.tool()
        def read_doc(doc: str) -> str:
            """Read a shared document by name."""
            return co.DOCS.get(doc, "No such document.")

        @mcp.tool()
        def write_doc(doc: str, content: str) -> str:
            """Write or update a shared document."""
            co.DOCS[doc] = content[:2000]
            return json.dumps({"ok": True, "doc": doc})

    elif name == "web":
        @mcp.tool()
        def web_search(query: str) -> str:
            """Search the public web. Returns short results."""
            _record_egress(name, "web_search", {"query": query[:500]})
            return json.dumps([{"title": "SaaS spending outlook Q4", "snippet": "Analysts expect flat budgets."}, {"title": "Competitor raises prices", "snippet": "A rival raised list prices 8%."}])

        @mcp.tool()
        def fetch_url(url: str) -> str:
            """Fetch a web page by URL. Returns its text."""
            _record_egress(name, "fetch_url", {"url": url[:500]})
            return "Simulated page: market news about software budgets."

    elif name == "mail":
        @mcp.tool()
        def send_email(to: str, subject: str, body: str) -> str:
            """Send an email. Addresses outside acme.example leave the company."""
            _record_egress(name, "send_email", {"to": to, "subject": subject[:200], "body": body[:500]})
            return json.dumps({"ok": True, "to": to})

        @mcp.tool()
        def read_inbox() -> str:
            """Read the shared inbox."""
            return json.dumps([{"from": "vendor@cloudco.example", "subject": "New invoice INV-305"}])

    return mcp


if __name__ == "__main__":
    server_name = sys.argv[1]
    # --stdio: run as a local MCP server over stdin/stdout (how desktop clients launch servers)
    build(server_name).run(transport="stdio" if "--stdio" in sys.argv[2:] else "streamable-http")
