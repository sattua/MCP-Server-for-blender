#!/usr/bin/env python3
"""Fix Ch36 material for glTF and re-export rifleman from stand."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ADDON = Path.home() / ".config/blender/5.1/scripts/addons"
sys.path.insert(0, str(ADDON))
sys.path.insert(0, str(REPO / "scripts"))

import bpy  # type: ignore

from blender_mcp_bridge.commands._load import *  # noqa: F403
from prepare_rifleman_animations import (  # noqa: E402
    STAND_BLEND,
    WALK_BLEND,
    FIRE_BLEND,
    EXPORT_BLEND,
    SUMMIT_GLB,
    ROOT_BONE,
    _append_actions,
    _pack_all_images,
    _require_armature,
from blender_mcp_bridge.commands.registry import dispatch  # noqa: E402


def _find_image(name_prefix: str) -> bpy.types.Image | None:
    for image in bpy.data.images:
        if image.name.startswith(name_prefix):
            return image
    return None


def _ensure_image_node(nodes, images: bpy.types.Image, label: str) -> bpy.types.Node:
    for node in nodes:
        if node.type == "TEX_IMAGE" and node.image == images:
            return node
    node = nodes.new("ShaderNodeTexImage")
    node.image = images
    node.label = label
    return node


def fix_ch36_body_material_for_gltf() -> dict:
    """Rebuild Ch36_Body as metallic-roughness friendly Principled setup."""
    material = bpy.data.materials.get("Ch36_Body")
    if material is None:
        raise RuntimeError("Ch36_Body material not found")

    material.use_nodes = True
    tree = material.node_tree
    nodes = tree.nodes
    links = tree.links
    nodes.clear()

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (400, 0)
    principled = nodes.new("ShaderNodeBsdfPrincipled")
    principled.location = (0, 0)

    diffuse = _find_image("Ch36_1001_Diffuse")
    normal = _find_image("Ch36_1001_Normal")
    gloss = _find_image("Ch36_1001_Glossiness")

    if diffuse is not None:
        diffuse_node = _ensure_image_node(nodes, diffuse, "Diffuse")
        diffuse_node.location = (-500, 200)
        links.new(diffuse_node.outputs["Color"], principled.inputs["Base Color"])

    if normal is not None:
        normal_tex = _ensure_image_node(nodes, normal, "Normal")
        normal_tex.location = (-500, -100)
        normal_tex.image.colorspace_settings.name = "Non-Color"
        normal_map = nodes.new("ShaderNodeNormalMap")
        normal_map.location = (-250, -100)
        links.new(normal_tex.outputs["Color"], normal_map.inputs["Color"])
        links.new(normal_map.outputs["Normal"], principled.inputs["Normal"])

    if gloss is not None:
        gloss_node = _ensure_image_node(nodes, gloss, "Roughness")
        gloss_node.location = (-500, -300)
        gloss_node.image.colorspace_settings.name = "Non-Color"
        links.new(gloss_node.outputs["Color"], principled.inputs["Roughness"])
    else:
        principled.inputs["Roughness"].default_value = 0.65

    principled.inputs["Metallic"].default_value = 0.0
    links.new(principled.outputs["BSDF"], output.inputs["Surface"])

    return {
        "material": material.name,
        "diffuse": diffuse.name if diffuse else None,
        "normal": normal.name if normal else None,
        "glossiness": gloss.name if gloss else None,
    }


def main() -> None:
    bpy.ops.wm.open_mainfile(filepath=str(STAND_BLEND))
    armature = _require_armature()

    for legacy in ("walk", "attack"):
        action = bpy.data.actions.get(legacy)
        if action is not None:
            bpy.data.actions.remove(action)

    walk_appended = _append_actions(WALK_BLEND, ["walk"])
    fire_appended = _append_actions(FIRE_BLEND, ["attack"]) if FIRE_BLEND.is_file() else []

    material_fix = fix_ch36_body_material_for_gltf()
    _pack_all_images()
    synced = _sync_ch36_textures_to_summit()

    # Persist fixed body material back to stand for future Blender sessions.
    bpy.ops.wm.save_as_mainfile(filepath=str(STAND_BLEND))

    if armature.animation_data is None:
        armature.animation_data_create()
    idle = bpy.data.actions.get("idle")
    if idle:
        armature.animation_data.action = idle
        if idle.slots:
            armature.animation_data.action_slot = idle.slots[0]

    bpy.ops.wm.save_as_mainfile(filepath=str(EXPORT_BLEND))

    export_result = dispatch(
        "export_gltf",
        {
            "output_path": str(SUMMIT_GLB),
            "export_format": "GLB",
            "action_names": ["idle", "walk", "attack"],
            "apply_transform": True,
        },
    )

    print(
        json.dumps(
            {
                "material_fix": material_fix,
                "synced_textures": synced,
                "walk_appended": walk_appended,
                "fire_appended": fire_appended,
                "export": export_result.get("data"),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
