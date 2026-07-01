#!/usr/bin/env python3
"""Inspect imported FBX run animation."""
from __future__ import annotations

import json
from pathlib import Path

import bpy

FBX = Path("/home/juan/Downloads/Basic Shooter Pack/rifle run.fbx")
STAND = Path("/home/juan/Documents/BlenderSaves/summit/riflemenStand.blend")

bpy.ops.wm.open_mainfile(filepath=str(STAND))
before = {o.name for o in bpy.data.objects}
bpy.ops.import_scene.fbx(filepath=str(FBX))

imported = [o for o in bpy.data.objects if o.name not in before]
arms = [o for o in imported if o.type == "ARMATURE"]
info = []
for arm in arms:
    action = arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None
    bones = [b.name for b in arm.data.bones[:5]]
    if action:
        act = bpy.data.actions[action]
        info.append(
            {
                "armature": arm.name,
                "action": action,
                "frames": [int(act.frame_range[0]), int(act.frame_range[1])],
                "bones": bones,
            }
        )

print(json.dumps(info, indent=2))
