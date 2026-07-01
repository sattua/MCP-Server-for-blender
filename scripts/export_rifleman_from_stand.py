#!/usr/bin/env python3
"""Re-merge rifleman from stand (painted mesh) and export GLB + textures."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ADDON = Path.home() / ".config/blender/5.1/scripts/addons"
sys.path.insert(0, str(ADDON))

import bpy  # type: ignore

from blender_mcp_bridge.commands._load import *  # noqa: F403

# Import merge from sibling script
sys.path.insert(0, str(REPO / "scripts"))
from prepare_rifleman_animations import merge_and_export  # noqa: E402

print(json.dumps({"export": merge_and_export()}, indent=2))
