import json
import shutil
from pathlib import Path

from swarm_graph import discover

FIX = Path(__file__).parent / "fixtures" / "client_config.json"


def test_classify_and_wrap(tmp_path, capsys):
    cfg = tmp_path / "mcp.json"
    shutil.copy(FIX, cfg)
    counts = discover.report(cfg, "test", do_wrap=True, python="python3")
    assert counts == {"covered": 1, "stdio": 3, "remote": 1}
    out = capsys.readouterr().out
    assert "fake-token-not-real" not in out                      # env values never printed
    assert json.loads(cfg.read_text()) == json.loads(FIX.read_text())   # original untouched
    wrapped = json.loads((tmp_path / "mcp.swarm-wrapped.json").read_text())["mcpServers"]
    assert discover.classify(wrapped["github"]) == "covered"
    args = wrapped["github"]["args"]
    assert args[args.index("--") + 1:] == ["npx", "-y", "@modelcontextprotocol/server-github"]   # original command kept
    assert wrapped["github"]["env"] == {"GITHUB_TOKEN": "fake-token-not-real"}   # env carried over unchanged
    assert wrapped["company-gateway"]["url"].startswith("https://")             # remote left as is
