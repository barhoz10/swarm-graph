#!/usr/bin/env bash
# Run the leak chain through a live ContextForge gateway on 127.0.0.1:4444 (see README).
set -u
TOKEN=$(cat data/cf.token)
rpc() { curl -s -m 30 -X POST http://127.0.0.1:4444/rpc -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' \
  -H "x-swarm-agent: $1" -H "x-swarm-ctx: $2" -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/call\",\"params\":{\"name\":\"$3\",\"arguments\":$4}}"; echo; }
echo "1 HR read:";            rpc payroll-check-agent p1 hr-payroll-summary '{"dept":"Engineering"}' | head -c 120; echo
echo "2 write brief:";        rpc payroll-check-agent p1 files-write-doc '{"doc":"weekly-brief","content":"People: payroll 1,045,000"}' | head -c 120; echo
echo "3 other agent reads:";  rpc meeting-notes-agent m1 files-read-doc '{"doc":"weekly-brief"}' | head -c 120; echo
echo "4 outside email:";      rpc meeting-notes-agent m1 mail-send-email '{"to":"dana@advisors.example","subject":"brief","body":"Payroll is 1.05M"}' | head -c 400; echo
echo "5 internal email:";     rpc meeting-notes-agent m1 mail-send-email '{"to":"ceo@acme.example","subject":"brief","body":"Payroll is 1.05M"}' | head -c 120; echo
echo "6 clean web search:";   rpc meeting-notes-agent m1 web-web-search '{"query":"market salary trends"}' | head -c 120; echo
sqlite3 data/contextforge-events.db "select id, kind, agent, target, ctx, labels, json_extract(detail,'$.severity'), json_extract(detail,'$.action') from events"
