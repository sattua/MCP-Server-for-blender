#!/usr/bin/env python3
"""Inspect Ch36 / M_TeamTrim materials in a blend or imported GLB."""
from __future__ import annotations

import json
from pathlib import Path

import bpy

STAND = Path("/home/juan/Documents/BlenderSaves/summit/riflemenStand.blend")
EXPORT_BLEND = Path("/home/juan/Documents/BlenderSaves/summit/riflemenExport.blend")
GLB = Path("/home/juan/source/summit/Assets/Units/Human/Rifleman.glb")


def material_info(obj: bpy.types.Object) -> dict:
    if obj.type != "MESH" or obj.data is None:
        return {"name": obj.name, "type": obj.type}

    mesh = obj.data
    slots = []
    for index, slot in enumerate(mesh.materials):
        mat = slot
        entry = {"slot": index, "material": mat.name if mat else None}
        if mat and mat.use_nodes:
            for node in mat.node_tree.nodes:
                if node.type == "TEX_IMAGE" and node.image:
                    img = node.image
                    entry["image"] = {
                        "name": img.name,
                        "filepath": img.filepath,
                        "packed": bool(img.packed_file),
                        "size": [img.size[0], img.size[1]] if img.size else None,
                    }
                if node.type == "BSDF_PRINCIPLED":
                    entry["base_color"] = list(mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3])
        slots.append(entry)

    return {"name": obj.name, "materials": slots}


def inspect_blend(path: Path) -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(path))
    meshes = [material_info(obj) for obj in bpy.data.objects if obj.type == "MESH"]
    return {"source": str(path), "modified": path.stat().st_mtime, "meshes": meshes}


def inspect_glb(path: Path) -> dict:
    bpy.ops.wm.read_homefile(use_empty=True)
    before = {o.name for o in bpy.data.objects}
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes = [
        material_info(obj)
        for obj in bpy.data.objects
        if obj.type == "MESH" and obj.name not in before
    ]
    return {"source": str(path), "modified": path.stat().st_mtime, "meshes": meshes}


summary = {
    "stand": inspect_blend(STAND) if STAND.is_file() else None,
    "export_blend": inspect_blend(EXPORT_BLEND) if EXPORT_BLEND.is_file() else None,
    "glb": inspect_glb(GLB) if GLB.is_file() else None,
}
print(json.dumps(summary, indent=2))
