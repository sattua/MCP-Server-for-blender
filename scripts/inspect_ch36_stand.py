#!/usr/bin/env python3
"""Detailed Ch36 material node dump from stand blend."""
from __future__ import annotations

import json
from pathlib import Path

import bpy

STAND = Path("/home/juan/Documents/BlenderSaves/summit/riflemenStand.blend")
bpy.ops.wm.open_mainfile(filepath=str(STAND))

ch36 = bpy.data.objects.get("Ch36")
out = {"object": None}
if ch36 and ch36.data:
    mesh = ch36.data
    mats = []
    for slot in mesh.materials:
        if slot is None:
            continue
        mat = slot
        nodes = []
        links = []
        if mat.use_nodes and mat.node_tree:
            for node in mat.node_tree.nodes:
                n = {"name": node.name, "type": node.type}
                if node.type == "TEX_IMAGE" and node.image:
                    img = node.image
                    n["image"] = {
                        "name": img.name,
                        "filepath": bpy.path.abspath(img.filepath) if img.filepath else "",
                        "packed": bool(img.packed_file),
                        "size": list(img.size),
                        "has_data": img.has_data,
                    }
                if node.type == "BSDF_PRINCIPLED":
                    n["base_color"] = list(node.inputs["Base Color"].default_value)
                nodes.append(n)
            for link in mat.node_tree.links:
                links.append(
                    {
                        "from": f"{link.from_node.name}.{link.from_socket.name}",
                        "to": f"{link.to_node.name}.{link.to_socket.name}",
                    }
                )
        mats.append({"material": mat.name, "nodes": nodes, "links": links})
    out["object"] = {"name": ch36.name, "materials": mats}

# All images in file
images = [
    {
        "name": img.name,
        "filepath": bpy.path.abspath(img.filepath) if img.filepath else "",
        "packed": bool(img.packed_file),
        "size": list(img.size),
        "users": img.users,
    }
    for img in bpy.data.images
]
out["images"] = images
print(json.dumps(out, indent=2))
