"""Start Lasso's mcp-gateway with the swarm-graph guardrail registered.

Lasso discovers only its built-in plugins, so this launcher imports ours first (the import
registers it), then hands over to Lasso's own CLI. Use it in place of `mcp-gateway`:

  python integrations/lasso/run_gateway.py --mcp-json-path mcp.json -p swarm-graph
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import swarm_graph_lasso  # noqa: E402,F401  registers the plugin

from mcp_gateway.gateway import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
