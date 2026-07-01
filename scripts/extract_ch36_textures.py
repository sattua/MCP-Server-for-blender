#!/usr/bin/env python3
"""Extract packed Ch36 textures from stand blend to PNG files for comparison."""
from __future__ import annotations

import hashlib
from pathlib import Path

import bpy

STAND = Path("/home/juan/Documents/BlenderSaves/summit/riflemenStand.blend")
OUT_DIR = Path("/home/juan/source/summit/Assets/Units/Human")

bpy.ops.wm.open_mainfile(filepath=str(STAND))

for image in bpy.data.images:
    if not image.name.startswith("Ch36_"):
        continue
    image.filepath_raw = str(OUT_DIR / image.name)
    image.file_format = "PNG"
    image.save()
    raw = image.pixels[:]
    # hash from file on disk
    data = (OUT_DIR / image.name).read_bytes()
    print(f"{image.name}: {len(data)} bytes md5={hashlib.md5(data).hexdigest()}")
