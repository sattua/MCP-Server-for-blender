from __future__ import annotations

from pathlib import Path

import bpy

from blender_mcp_bridge.action_utils import (
    create_natural_idle_action,
    create_rifle_attack_action,
    create_static_action_from_action,
    delete_imported_objects,
    remap_action_bone_prefix,
    remove_action_if_exists,
    strip_bone_location,
)
from blender_mcp_bridge.commands.registry import register_command
from blender_mcp_bridge.commands.scene_query import _require_object


@register_command("duplicate_action")
def duplicate_action(source_name: str, new_name: str) -> dict:
    source = bpy.data.actions.get(source_name)
    if source is None:
        raise ValueError(f"Action '{source_name}' not found")
    if bpy.data.actions.get(new_name):
        raise ValueError(f"Action '{new_name}' already exists")
    copy = source.copy()
    copy.name = new_name
    return {"source": source_name, "new_name": copy.name}


@register_command("strip_action_root_motion")
def strip_action_root_motion(action_name: str, root_bone: str = "mixamorig1:Hips") -> dict:
    action = bpy.data.actions.get(action_name)
    if action is None:
        raise ValueError(f"Action '{action_name}' not found")
    result = strip_bone_location(action, root_bone)
    result["action"] = action_name
    result["ok"] = True
    return result


@register_command("create_natural_idle_action")
def create_natural_idle_action_cmd(
    armature_name: str = "Armature",
    source_action: str = "walk",
    idle_name: str = "idle",
    source_frame: int = 1,
    frame_end: int = 48,
    root_bone: str = "mixamorig1:Hips",
) -> dict:
    armature = _require_object(armature_name, bpy.types.Armature)
    source = bpy.data.actions.get(source_action)
    if source is None:
        raise ValueError(f"Action '{source_action}' not found")

    idle = create_natural_idle_action(
        armature=armature,
        source_action=source,
        name=idle_name,
        source_frame=source_frame,
        frame_end=frame_end,
        root_bone=root_bone,
    )

    armature.animation_data.action = idle
    if idle.slots:
        armature.animation_data.action_slot = idle.slots[0]

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = int(frame_end)

    return {
        "idle_name": idle.name,
        "frame_end": int(frame_end),
        "source_action": source_action,
        "source_frame": int(source_frame),
        "style": "natural_breathing",
    }


@register_command("create_rifle_attack_action")
def create_rifle_attack_action_cmd(
    armature_name: str = "Armature",
    attack_name: str = "attack",
    frame_end: int = 24,
    root_bone: str = "mixamorig1:Hips",
    source_action: str | None = None,
    source_frame: int = 1,
) -> dict:
    armature = _require_object(armature_name, bpy.types.Armature)
    legacy_source = bpy.data.actions.get(source_action) if source_action else None

    attack = create_rifle_attack_action(
        armature=armature,
        name=attack_name,
        frame_end=frame_end,
        root_bone=root_bone,
        source_action=legacy_source,
        source_frame=source_frame,
    )

    armature.animation_data.action = attack
    if attack.slots:
        armature.animation_data.action_slot = attack.slots[0]

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = int(frame_end)

    return {
        "attack_name": attack.name,
        "frame_end": int(frame_end),
        "source_action": source_action,
        "source_frame": int(source_frame),
        "style": "rifle_aim_forward_recoil",
        "key_frames": sorted({1, max(2, int(frame_end * 0.12)), max(4, int(frame_end * 0.22)),
                            max(6, int(frame_end * 0.33)), max(10, int(frame_end * 0.58)), int(frame_end)}),
    }


@register_command("create_idle_action")
def create_idle_action(
    source_action: str,
    idle_name: str = "idle",
    frame_end: int = 24,
) -> dict:
    source = bpy.data.actions.get(source_action)
    if source is None:
        raise ValueError(f"Action '{source_action}' not found")
    if bpy.data.actions.get(idle_name):
        remove_action_if_exists(idle_name)
    idle = create_static_action_from_action(source, idle_name, frame_end=frame_end)
    return {"idle_name": idle.name, "frame_end": frame_end, "source_action": source_action}


@register_command("prepare_rifleman_locomotion")
def prepare_rifleman_locomotion(
    gltf_path: str,
    armature_name: str = "Armature",
    source_bone_prefix: str = "mixamorig:",
    target_bone_prefix: str = "mixamorig1:",
    root_bone: str = "mixamorig1:Hips",
    walk_name: str = "walk",
    idle_name: str = "idle",
    idle_frame_end: int = 24,
) -> dict:
    """Import full walk from GLB, remap bones, strip hip translation, create idle."""
    path = Path(gltf_path).expanduser().resolve()
    if not path.is_file():
        raise ValueError(f"GLTF not found: {path}")

    armature = _require_object(armature_name, bpy.types.Armature)
    before_objects = {obj.name for obj in bpy.data.objects}

    bpy.ops.import_scene.gltf(filepath=str(path))

    imported_armatures = [
        obj
        for obj in bpy.data.objects
        if obj.type == "ARMATURE" and obj.name not in before_objects
    ]
    if not imported_armatures:
        raise ValueError("GLTF import did not add an armature")

    imported_arm = imported_armatures[0]
    if imported_arm.animation_data is None or imported_arm.animation_data.action is None:
        raise ValueError("Imported armature has no action")

    source_action = imported_arm.animation_data.action
    for legacy_name in ("mixamo.com", walk_name, idle_name):
        remove_action_if_exists(legacy_name)

    walk = source_action.copy()
    walk.name = walk_name

    remapped = remap_action_bone_prefix(walk, source_bone_prefix, target_bone_prefix)
    strip_result = strip_bone_location(walk, root_bone)
    walk.use_cyclic = True
    walk.use_fake_user = True

    idle = create_static_action_from_action(walk, idle_name, frame_end=idle_frame_end)

    if armature.animation_data is None:
        armature.animation_data_create()
    armature.animation_data.action = walk
    if walk.slots:
        armature.animation_data.action_slot = walk.slots[0]

    imported_names = {obj.name for obj in bpy.data.objects} - before_objects
    delete_imported_objects(imported_names)

    for action in list(bpy.data.actions):
        if action.name.startswith("mixamo.com") and action.name not in {walk_name, idle_name}:
            bpy.data.actions.remove(action)
    if source_action.users == 0 and source_action.name in bpy.data.actions:
        bpy.data.actions.remove(source_action)

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = int(walk.curve_frame_range[1])

    return {
        "walk": walk.name,
        "idle": idle.name,
        "remapped_fcurves": remapped,
        "root_motion_stripped": strip_result,
        "frame_end": int(walk.curve_frame_range[1]),
        "gltf_source": str(path),
    }
