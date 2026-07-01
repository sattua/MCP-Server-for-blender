#!/usr/bin/env python3
"""Run a single bridge command headless: blender file.blend --background --python run_command.py -- ping"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# When run inside Blender, repo commands are on path via addon install or explicit path
REPO_ROOT = Path(__file__).resolve().parents[1]
ADDON_ROOT = REPO_ROOT / "blender_addon"
if str(ADDON_ROOT) not in sys.path:
    sys.path.insert(0, str(ADDON_ROOT))

import bpy  # type: ignore[import-untyped]

from blender_mcp_bridge.commands._load import *  # noqa: F403
from blender_mcp_bridge.commands.registry import dispatch


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: blender file.blend --background --python run_command.py -- '{\"command\":\"ping\",\"args\":{}}'")
        raise SystemExit(1)

    payload = json.loads(sys.argv[-1])
    command = payload["command"]
    args = payload.get("args", {})
    result = dispatch(command, args)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
