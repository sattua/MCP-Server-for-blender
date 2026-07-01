#!/usr/bin/env python3
"""Print scene summary from a .blend file."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy

blend = Path("/home/juan/Documents/BlenderSaves/summit/riflemenStand.blend")
bpy.ops.wm.open_mainfile(filepath=str(blend))

armatures = [o.name for o in bpy.data.objects if o.type == "ARMATURE"]
actions = [
    {
        "name": a.name,
        "frames": [int(a.frame_range[0]), int(a.frame_range[1])],
        "cyclic": a.use_cyclic,
    }
    for a in bpy.data.actions
]
meshes = [o.name for o in bpy.data.objects if o.type == "MESH"]
children = {o.name: o.parent.name if o.parent else None for o in bpy.data.objects}

bones = []
for name in armatures:
    obj = bpy.data.objects[name]
    if obj.data:
        bones = [b.name for b in obj.data.bones[:8]]
        bones.append("...")

print(
    json.dumps(
        {
            "blend": str(blend),
            "armatures": armatures,
            "sample_bones": bones,
            "actions": actions,
            "mesh_objects": meshes[:20],
            "parents": {k: v for k, v in children.items() if v},
        },
        indent=2,
    )
)
