#!/usr/bin/env python3
"""Create Gentes Cyborg V1, validate, preview silhouette, export to Summit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ADDON = REPO / "blender_addon"
if str(ADDON) not in sys.path:
    sys.path.insert(0, str(ADDON))

import bpy  # type: ignore

from blender_mcp_bridge.commands._load import *  # noqa: F403
from blender_mcp_bridge.commands.registry import dispatch

BLEND_DIR = Path("/home/juan/Documents/BlenderSaves/summit")
OUTPUT_BLEND = BLEND_DIR / "gentesCyborgExport.blend"
SILHOUETTE_PNG = BLEND_DIR / "gentes_cyborg_v1_silhouette.png"
SUMMIT_GLB = Path("/home/juan/source/summit/Assets/Units/Gentes/Cyborg.glb")


def main() -> None:
    BLEND_DIR.mkdir(parents=True, exist_ok=True)
    SUMMIT_GLB.parent.mkdir(parents=True, exist_ok=True)

    create = dispatch("create_summit_gentes_cyborg_v1", {"clear_existing": True})
    print("create_summit_gentes_cyborg_v1:", json.dumps(create, indent=2))

    validation = dispatch(
        "validate_rts_asset",
        {"root_name": "GentesCyborg", "asset_kind": "infantry"},
    )
    print("validate_rts_asset:", json.dumps(validation, indent=2))

    silhouette = dispatch(
        "validate_rts_silhouette",
        {"root_name": "GentesCyborg", "asset_kind": "infantry"},
    )
    print("validate_rts_silhouette:", json.dumps(silhouette, indent=2))

    preview = dispatch(
        "render_rts_silhouette_preview",
        {
            "root_name": "GentesCyborg",
            "output_path": str(SILHOUETTE_PNG),
            "camera_height_m": 20.0,
            "resolution": 512,
        },
    )
    print("render_rts_silhouette_preview:", json.dumps(preview, indent=2))

    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT_BLEND))

    export = dispatch(
        "export_gltf",
        {
            "output_path": str(SUMMIT_GLB),
            "export_format": "GLB",
            "action_names": ["idle", "walk", "attack"],
            "apply_transform": True,
        },
    )
    print("export_gltf:", json.dumps(export, indent=2))


if __name__ == "__main__":
    main()
