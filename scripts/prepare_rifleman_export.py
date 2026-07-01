#!/usr/bin/env python3
"""Merge idle/walk/attack blends and export Rifleman.glb to Summit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ADDON = Path.home() / ".config/blender/5.1/scripts/addons"
sys.path.insert(0, str(ADDON))

import bpy  # type: ignore

from blender_mcp_bridge.commands._load import *  # noqa: F403
from blender_mcp_bridge.commands.registry import dispatch

BLEND_DIR = Path("/home/juan/Documents/BlenderSaves/summit")
WALK_BLEND = BLEND_DIR / "riflemenwalk.blend"
STAND_BLEND = BLEND_DIR / "riflemenStand.blend"
FIRE_BLEND = BLEND_DIR / "riflemenfire.blend"
EXPORT_BLEND = BLEND_DIR / "riflemenExport.blend"
SUMMIT_GLB = Path("/home/juan/source/summit/Assets/Units/Human/Rifleman.glb")


def _append_actions(blend_path: Path, action_names: list[str]) -> list[str]:
    appended: list[str] = []
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        to_load = [name for name in data_from.actions if name in action_names]
        data_to.actions = to_load
        appended.extend(to_load)
    return appended


def main() -> None:
    if not WALK_BLEND.is_file():
        raise SystemExit(f"Missing walk blend: {WALK_BLEND}")

    bpy.ops.wm.open_mainfile(filepath=str(WALK_BLEND))

    for legacy in ("idle", "attack"):
        action = bpy.data.actions.get(legacy)
        if action is not None:
            bpy.data.actions.remove(action)

    stand_appended = _append_actions(STAND_BLEND, ["idle"]) if STAND_BLEND.is_file() else []
    fire_appended = _append_actions(FIRE_BLEND, ["attack"]) if FIRE_BLEND.is_file() else []

    missing = [name for name in ("idle", "walk", "attack") if bpy.data.actions.get(name) is None]
    if missing:
        raise SystemExit(f"Missing actions after merge: {missing}")

    for action in bpy.data.actions:
        action.use_fake_user = True

    obj = bpy.data.objects.get("Armature")
    if obj and obj.animation_data is None:
        obj.animation_data_create()
    if obj and obj.animation_data and bpy.data.actions.get("idle"):
        idle = bpy.data.actions["idle"]
        obj.animation_data.action = idle
        if idle.slots:
            obj.animation_data.action_slot = idle.slots[0]

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.ops.wm.save_as_mainfile(filepath=str(EXPORT_BLEND))

    scale_result = dispatch("validate_scene_scale", {"reference_object": "Ch36"})
    walk_motion = dispatch(
        "validate_action_root_motion",
        {"action_name": "walk", "root_bone": "mixamorig1:Hips"},
    )

    export_result = dispatch(
        "export_gltf",
        {
            "output_path": str(SUMMIT_GLB),
            "export_format": "GLB",
            "action_names": ["idle", "walk", "attack"],
            "apply_transform": True,
        },
    )

    summary = {
        "export_blend": str(EXPORT_BLEND),
        "output_glb": str(SUMMIT_GLB),
        "appended_from_stand": stand_appended,
        "appended_from_fire": fire_appended,
        "actions": [action.name for action in bpy.data.actions],
        "scale": scale_result.get("data"),
        "walk_root_motion": walk_motion.get("data"),
        "export": export_result.get("data"),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
