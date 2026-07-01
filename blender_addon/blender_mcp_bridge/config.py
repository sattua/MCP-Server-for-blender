from __future__ import annotations

import json
import os
from pathlib import Path


def load_bridge_config() -> dict:
    config_path = os.environ.get("BLENDER_MCP_CONFIG")
    candidates: list[Path] = []

    if config_path:
        candidates.append(Path(config_path))

    candidates.append(Path.home() / "source" / "blender_mcp_server" / "config.json")

    # Dev layout: repo/blender_addon/blender_mcp_bridge/config.py → repo root
    repo_root = Path(__file__).resolve().parents[2]
    candidates.extend([repo_root / "config.json", repo_root / "config.example.json"])

    for path in candidates:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))

    return {}
