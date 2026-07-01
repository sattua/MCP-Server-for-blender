#!/usr/bin/env python3
"""Regenerate rifleman walk (rifle run) + attack from riflemenStand.blend."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ADDON = Path.home() / ".config/blender/5.1/scripts/addons"
sys.path.insert(0, str(ADDON))

import bpy  # type: ignore

from blender_mcp_bridge.action_utils import (
    create_rifle_attack_action,
    delete_imported_objects,
    remap_action_bone_prefix,
    remove_action_if_exists,
    strip_bone_location,
)
from blender_mcp_bridge.commands.registry import dispatch

BLEND_DIR = Path("/home/juan/Documents/BlenderSaves/summit")
STAND_BLEND = BLEND_DIR / "riflemenStand.blend"
WALK_BLEND = BLEND_DIR / "riflemenwalk.blend"
FIRE_BLEND = BLEND_DIR / "riflemenfire.blend"
EXPORT_BLEND = BLEND_DIR / "riflemenExport.blend"
SUMMIT_GLB = Path("/home/juan/source/summit/Assets/Units/Human/Rifleman.glb")
SUMMIT_TEXTURE_DIR = Path("/home/juan/source/summit/Assets/Units/Human")
RUN_FBX = Path("/home/juan/Downloads/Basic Shooter Pack/rifle run.fbx")

ARMATURE_NAME = "Armature"
ROOT_BONE = "mixamorig1:Hips"
SOURCE_PREFIX = "mixamorig:"
TARGET_PREFIX = "mixamorig1:"
RIFLE_OBJECT_NAMES = ("Cylinder", "Rifle", "rifle")


def _require_armature(name: str = ARMATURE_NAME) -> bpy.types.Object:
    obj = bpy.data.objects.get(name)
    if obj is None or obj.type != "ARMATURE":
        raise RuntimeError(f"Armature '{name}' not found")
    return obj


def _ensure_rifle_parented(armature: bpy.types.Object) -> str | None:
    hand_bone = f"{TARGET_PREFIX}RightHand"
    for rifle_name in RIFLE_OBJECT_NAMES:
        rifle = bpy.data.objects.get(rifle_name)
        if rifle is None:
            continue
        rifle.parent = armature
        rifle.parent_type = "BONE"
        rifle.parent_bone = hand_bone
        return rifle_name
    return None


def _import_run_action(
    armature: bpy.types.Object,
    fbx_path: Path,
    walk_name: str = "walk",
) -> bpy.types.Action:
    if not fbx_path.is_file():
        raise FileNotFoundError(f"Run FBX missing: {fbx_path}")

    before_objects = {obj.name for obj in bpy.data.objects}
    bpy.ops.import_scene.fbx(filepath=str(fbx_path))

    imported_armatures = [
        obj
        for obj in bpy.data.objects
        if obj.type == "ARMATURE" and obj.name not in before_objects
    ]
    if not imported_armatures:
        raise RuntimeError("FBX import did not add an armature")

    imported_arm = imported_armatures[0]
    if imported_arm.animation_data is None or imported_arm.animation_data.action is None:
        raise RuntimeError("Imported run FBX has no action")

    source_action = imported_arm.animation_data.action

    walk = source_action.copy()
    walk.name = walk_name
    remapped = remap_action_bone_prefix(walk, SOURCE_PREFIX, TARGET_PREFIX)
    if remapped == 0:
        raise RuntimeError("No fcurves remapped — check bone prefix")

    strip_result = strip_bone_location(walk, ROOT_BONE)
    walk.use_cyclic = True
    walk.use_fake_user = True

    imported_names = {obj.name for obj in bpy.data.objects} - before_objects
    delete_imported_objects(imported_names)

    for action in list(bpy.data.actions):
        if action.users == 0:
            bpy.data.actions.remove(action)

    if armature.animation_data is None:
        armature.animation_data_create()
    armature.animation_data.action = walk
    if walk.slots:
        armature.animation_data.action_slot = walk.slots[0]

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = int(walk.frame_range[1])

    return walk, strip_result


def build_walk_blend() -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(STAND_BLEND))
    armature = _require_armature()

    for legacy in ("walk", "attack"):
        remove_action_if_exists(legacy)

    walk, strip_result = _import_run_action(armature, RUN_FBX)
    bpy.ops.wm.save_as_mainfile(filepath=str(WALK_BLEND))

    return {
        "walk_blend": str(WALK_BLEND),
        "walk_frames": [int(walk.frame_range[0]), int(walk.frame_range[1])],
        "root_motion_stripped": strip_result,
    }


def build_fire_blend() -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(STAND_BLEND))
    armature = _require_armature()
    rifle_name = _ensure_rifle_parented(armature)

    remove_action_if_exists("attack")
    attack = create_rifle_attack_action(
        armature=armature,
        name="attack",
        frame_end=24,
        root_bone=ROOT_BONE,
    )

    armature.animation_data.action = attack
    if attack.slots:
        armature.animation_data.action_slot = attack.slots[0]

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = int(attack.frame_range[1])
    bpy.ops.wm.save_as_mainfile(filepath=str(FIRE_BLEND))

    return {
        "fire_blend": str(FIRE_BLEND),
        "attack_frames": [int(attack.frame_range[0]), int(attack.frame_range[1])],
        "rifle_object": rifle_name,
    }


def _append_actions(blend_path: Path, action_names: list[str]) -> list[str]:
    appended: list[str] = []
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        to_load = [name for name in data_from.actions if name in action_names]
        data_to.actions = to_load
        appended.extend(to_load)
    return appended


def _find_image(name_prefix: str) -> bpy.types.Image | None:
    for image in bpy.data.images:
        if image.name.startswith(name_prefix):
            return image
    return None


def fix_ch36_body_material_for_gltf() -> dict:
    """Rebuild Ch36_Body for glTF metallic-roughness (diffuse -> base color)."""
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
        diffuse_node = nodes.new("ShaderNodeTexImage")
        diffuse_node.image = diffuse
        diffuse_node.label = "Diffuse"
        diffuse_node.location = (-500, 200)
        links.new(diffuse_node.outputs["Color"], principled.inputs["Base Color"])

    if normal is not None:
        normal_tex = nodes.new("ShaderNodeTexImage")
        normal_tex.image = normal
        normal_tex.label = "Normal"
        normal_tex.location = (-500, -100)
        normal_tex.image.colorspace_settings.name = "Non-Color"
        normal_map = nodes.new("ShaderNodeNormalMap")
        normal_map.location = (-250, -100)
        links.new(normal_tex.outputs["Color"], normal_map.inputs["Color"])
        links.new(normal_map.outputs["Normal"], principled.inputs["Normal"])

    if gloss is not None:
        gloss_node = nodes.new("ShaderNodeTexImage")
        gloss_node.image = gloss
        gloss_node.label = "Roughness"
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


def _sync_ch36_textures_to_summit() -> list[str]:
    """Write packed Ch36 PBR images from the open blend to Summit Assets."""
    SUMMIT_TEXTURE_DIR.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for image in bpy.data.images:
        if not image.name.startswith("Ch36_"):
            continue
        if image.size[0] == 0 or image.size[1] == 0:
            continue
        target = SUMMIT_TEXTURE_DIR / (
            image.name if image.name.startswith("Rifleman_") else f"Rifleman_{image.name}"
        )
        image.filepath_raw = str(target)
        image.file_format = "PNG"
        if image.packed_file:
            image.unpack(method="WRITE_LOCAL")
        image.save()
        if target.is_file():
            written.append(str(target))
    return written


def _pack_all_images() -> None:
    try:
        bpy.ops.file.pack_all()
    except RuntimeError:
        pass


def merge_and_export() -> dict:
    if not STAND_BLEND.is_file():
        raise FileNotFoundError(STAND_BLEND)
    if not WALK_BLEND.is_file():
        raise FileNotFoundError(WALK_BLEND)

    # Stand holds the latest painted mesh/textures; append locomotion + attack clips.
    bpy.ops.wm.open_mainfile(filepath=str(STAND_BLEND))
    armature = _require_armature()

    for legacy in ("walk", "attack"):
        action = bpy.data.actions.get(legacy)
        if action is not None:
            bpy.data.actions.remove(action)

    walk_appended = _append_actions(WALK_BLEND, ["walk"])
    fire_appended = _append_actions(FIRE_BLEND, ["attack"]) if FIRE_BLEND.is_file() else []

    missing = [name for name in ("idle", "walk", "attack") if bpy.data.actions.get(name) is None]
    if missing:
        raise RuntimeError(f"Missing actions after merge: {missing}")

    for action in bpy.data.actions:
        action.use_fake_user = True

    for action in list(bpy.data.actions):
        if action.name not in {"idle", "walk", "attack"}:
            bpy.data.actions.remove(action)

    if armature.animation_data is None:
        armature.animation_data_create()
    idle = bpy.data.actions["idle"]
    armature.animation_data.action = idle
    if idle.slots:
        armature.animation_data.action_slot = idle.slots[0]

    fix_ch36_body_material_for_gltf()
    _pack_all_images()
    synced_textures = _sync_ch36_textures_to_summit()
    bpy.ops.wm.save_as_mainfile(filepath=str(STAND_BLEND))

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.ops.wm.save_as_mainfile(filepath=str(EXPORT_BLEND))

    scale_result = dispatch("validate_scene_scale", {"reference_object": "Ch36"})
    walk_motion = dispatch(
        "validate_action_root_motion",
        {"action_name": "walk", "root_bone": ROOT_BONE},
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

    return {
        "export_blend": str(EXPORT_BLEND),
        "output_glb": str(SUMMIT_GLB),
        "mesh_source": str(STAND_BLEND),
        "appended_walk": walk_appended,
        "appended_from_fire": fire_appended,
        "synced_textures": synced_textures,
        "actions": [action.name for action in bpy.data.actions],
        "scale": scale_result.get("data"),
        "walk_root_motion": walk_motion.get("data"),
        "export": export_result.get("data"),
    }


def main() -> None:
    summary = {
        "walk": build_walk_blend(),
        "fire": build_fire_blend(),
        "export": merge_and_export(),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
