#!/usr/bin/env bash
# ./run.sh up       start 8 MCP servers, the gateway and the agent swarm (GATEWAY_MODE=enforce to block confirmed leaks)
# ./run.sh drive    send the company work (options: --every 8 --count 60)
# ./run.sh status   live counts from the gateway
# ./run.sh report   traffic, graph and chain alerts
# ./run.sh down     stop everything
# ./run.sh reset    delete recorded events
# ./run.sh smoke    fresh start without LLM agents, replay a leak chain through the gateway, check the result
# ./run.sh localcheck  local proxy: a client launches proxied stdio MCP servers; a laptop-side leak is refused
# ./run.sh checkall every automated check: unit tests, smoke (plain, redact+autocut), localcheck, eval; plugins if their venvs exist
# ./run.sh bench    end-to-end latency the gateway adds (direct MCP client vs through the gateway)
# ./run.sh demo     fresh start in enforce mode, then the 2-minute story (open http://127.0.0.1:8700/ui)
set -euo pipefail
cd "$(dirname "$0")"
PY=.venv/bin/python
mkdir -p logs data

# Test commands restart the swarm and wipe events; refuse while a real-agent run is going.
guard() {
  if pgrep -f "swarm_graph.agents" >/dev/null && [ "${FORCE:-0}" != "1" ]; then
    echo "A swarm with LLM agents is running. Wait for it, or stop it with ./run.sh down (FORCE=1 to override)." >&2
    exit 2
  fi
}

case "${1:-}" in
  up)
    "$0" down >/dev/null   # never leave an older swarm running behind a new pid file
    : > logs/pids
    for s in tickets crm finance hr code files web mail; do
      nohup "$PY" -m swarm_graph.servers "$s" > "logs/server-$s.log" 2>&1 &
      echo $! >> logs/pids
    done
    sleep 3
    nohup "$PY" -m swarm_graph.gateway > logs/gateway.log 2>&1 &
    echo $! >> logs/pids
    sleep 4
    if [ "${SWARM_NO_AGENTS:-0}" != "1" ]; then
      nohup "$PY" -m swarm_graph.agents > logs/agents.log 2>&1 &
      echo $! >> logs/pids
    fi
    echo "Up (mode: ${GATEWAY_MODE:-monitor}). Dashboard: http://127.0.0.1:8700/ui  Send work with: ./run.sh drive"
    ;;
  drive) shift; "$PY" -m swarm_graph.driver "$@" ;;
  status) curl -s http://127.0.0.1:8700/stats; echo ;;
  report) "$PY" -m swarm_graph.report ;;
  down)
    if [ -f logs/pids ]; then kill $(cat logs/pids) 2>/dev/null || true; rm -f logs/pids; fi
    # anything still holding the swarm ports (left from an older run)
    for port in 8700 9101 9102 9103 9104 9105 9106 9107 9108; do
      pid=$(lsof -nP -t -iTCP:$port -sTCP:LISTEN 2>/dev/null || true)
      [ -n "$pid" ] && kill $pid 2>/dev/null || true
    done
    sleep 1
    echo "Down."
    ;;
  reset) rm -f data/events.db data/egress.jsonl; echo "Events cleared." ;;
  smoke)
    guard
    "$0" down >/dev/null
    rm -f data/events.db data/egress.jsonl
    GATEWAY_MODE=enforce SWARM_REVIEW=0 SWARM_NO_AGENTS=1 SWARM_AUTOCUT_SECS="${SWARM_AUTOCUT_SECS:-}" SWARM_REDACT="${SWARM_REDACT:-}" "$0" up >/dev/null
    sleep 6
    "$PY" -m swarm_graph.smoke; rc=$?
    "$0" down >/dev/null
    exit $rc
    ;;
  localcheck)
    guard
    "$0" down >/dev/null
    rm -f data/events.db data/egress.jsonl
    GATEWAY_MODE=enforce SWARM_REVIEW="${SWARM_REVIEW:-0}" SWARM_NO_AGENTS=1 "$0" up >/dev/null
    sleep 6
    "$PY" -m swarm_graph.localcheck; rc=$?
    "$0" down >/dev/null
    exit $rc
    ;;
  bench)
    guard
    "$0" down >/dev/null
    rm -f data/events.db
    GATEWAY_MODE=enforce SWARM_REVIEW=0 SWARM_NO_AGENTS=1 "$0" up >/dev/null
    sleep 6
    "$PY" -m swarm_graph.bench; rc=$?
    "$0" down >/dev/null
    exit $rc
    ;;
  checkall)
    guard
    rc=0
    "$PY" -m pytest -q || rc=1
    "$0" smoke || rc=1
    SWARM_REDACT=1 SWARM_AUTOCUT_SECS=300 "$0" smoke || rc=1
    "$0" localcheck || rc=1
    "$PY" -m swarm_graph.evalset >/dev/null && grep "Value matching (inline)" ../docs/poc_results/results/eval-results.md || rc=1
    if [ -x .venv-cf/bin/python ]; then .venv-cf/bin/python -W ignore integrations/contextforge/test_plugin.py || rc=1; fi
    if [ -x .venv-lasso/bin/python ]; then .venv-lasso/bin/python integrations/lasso/check.py || rc=1; fi
    [ $rc = 0 ] && echo "ALL CHECKS PASSED" || echo "SOME CHECKS FAILED"
    exit $rc
    ;;
  demo)
    guard
    "$0" down >/dev/null
    rm -f data/events.db data/egress.jsonl
    GATEWAY_MODE=enforce "$0" up
    sleep 6
    echo "Open http://127.0.0.1:8700/ui and start recording."
    "$PY" -m swarm_graph.driver --scenario demo --every 15
    echo "All demo tasks sent. Agents finish in a minute or two; watch the dashboard."
    ;;
  *) sed -n '2,14p' "$0" ;;
esac
