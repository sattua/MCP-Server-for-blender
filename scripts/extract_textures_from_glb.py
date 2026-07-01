#!/usr/bin/env python3
"""Extract Ch36 PBR textures from exported GLB to Summit sidecar PNGs."""
from __future__ import annotations

from pathlib import Path

import bpy

GLB = Path("/home/juan/source/summit/Assets/Units/Human/Rifleman.glb")
OUT_DIR = Path("/home/juan/source/summit/Assets/Units/Human")

bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(GLB))

for image in bpy.data.images:
    if not image.name.startswith("Ch36_"):
        continue
    if image.size[0] == 0:
        continue
    target = OUT_DIR / f"Rifleman_{image.name}.png" if not image.name.endswith(".png") else OUT_DIR / f"Rifleman_{image.name}"
    if image.name.endswith(".png"):
        target = OUT_DIR / f"Rifleman_{image.name}"
    else:
        target = OUT_DIR / f"Rifleman_{image.name}.png"
    image.filepath_raw = str(target)
    image.file_format = "PNG"
    image.save()
    print(f"Wrote {target.name}: {target.stat().st_size} bytes")
