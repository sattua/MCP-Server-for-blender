#!/usr/bin/env python3
"""Start MCP HTTP bridge inside a running Blender process (GUI or background)."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def _bootstrap_addon_path() -> None:
    addon_root = Path.home() / ".config/blender/5.1/scripts/addons"
    if addon_root.is_dir() and str(addon_root) not in sys.path:
        sys.path.insert(0, str(addon_root))

    repo_root = Path(__file__).resolve().parents[1]
    os.environ.setdefault("BLENDER_MCP_CONFIG", str(repo_root / "config.json"))


_bootstrap_addon_path()

import bpy  # type: ignore[import-untyped]

from blender_mcp_bridge import http_server
from blender_mcp_bridge.config import load_bridge_config


def _keepalive() -> float:
    return 1.0


def main() -> None:
    if http_server.is_running():
        print("[BlenderMCPBridge] Already running")
        return

    config = load_bridge_config()
    host = config.get("bridge_host", "127.0.0.1")
    port = int(config.get("bridge_port", 9876))
    http_server.start_server(host=host, port=port)
    bpy.app.timers.register(_keepalive, persistent=True)

    blend = bpy.data.filepath or "(unsaved)"
    print(f"[BlenderMCPBridge] Ready at http://{host}:{port} | blend={blend}")


main()
