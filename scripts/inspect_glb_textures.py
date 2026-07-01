#!/usr/bin/env python3
"""Verify diffuse embedded in exported GLB."""
from __future__ import annotations

import json
from pathlib import Path

import bpy

GLB = Path("/home/juan/source/summit/Assets/Units/Human/Rifleman.glb")
bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(GLB))

images = [
    {
        "name": img.name,
        "size": list(img.size),
        "filepath": img.filepath,
        "packed": bool(img.packed_file),
    }
    for img in bpy.data.images
    if img.name not in {"Render Result", "Viewer Node"}
]

ch36 = bpy.data.objects.get("Ch36")
mat_info = None
if ch36 and ch36.data and ch36.data.materials:
    mat = ch36.data.materials[0]
    if mat and mat.node_tree:
        links = []
        for link in mat.node_tree.links:
            links.append(f"{link.from_node.name}->{link.to_node.name}.{link.to_socket.name}")
        mat_info = {"material": mat.name, "links": links}

print(json.dumps({"images": images, "ch36_material": mat_info}, indent=2))
