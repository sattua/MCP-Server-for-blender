from __future__ import annotations

import bpy
from mathutils import Euler

from blender_mcp_bridge.commands.registry import register_command
from blender_mcp_bridge.commands.scene_query import _require_object


def _get_action(name: str) -> bpy.types.Action:
    action = bpy.data.actions.get(name)
    if action is None:
        names = [a.name for a in bpy.data.actions][:20]
        raise ValueError(f"Action '{name}' not found. Existing: {names}")
    return action


def _resolve_pose_bone(armature_obj: bpy.types.Object, bone_name: str) -> bpy.types.PoseBone:
    pose_bone = armature_obj.pose.bones.get(bone_name)
    if pose_bone is not None:
        return pose_bone

    hints = [b.name for b in armature_obj.pose.bones][:30]
    raise ValueError(f"Bone '{bone_name}' not found on '{armature_obj.name}'. Examples: {hints}")


@register_command("create_action")
def create_action(name: str) -> dict:
    if bpy.data.actions.get(name):
        raise ValueError(f"Action '{name}' already exists")
    action = bpy.data.actions.new(name=name)
    return {"name": action.name, "created": True}


@register_command("rename_action")
def rename_action(old_name: str, new_name: str) -> dict:
    action = _get_action(old_name)
    action.name = new_name
    return {"old_name": old_name, "new_name": action.name}


@register_command("set_active_action")
def set_active_action(armature_name: str, action_name: str) -> dict:
    obj = _require_object(armature_name, bpy.types.Armature)
    action = _get_action(action_name)
    if obj.animation_data is None:
        obj.animation_data_create()
    obj.animation_data.action = action
    return {"armature": armature_name, "action": action.name}


@register_command("set_frame")
def set_frame(frame: int) -> dict:
    bpy.context.scene.frame_set(int(frame))
    return {"frame": bpy.context.scene.frame_current}


@register_command("set_bone_rotation_keyframe")
def set_bone_rotation_keyframe(
    armature_name: str,
    bone_name: str,
    frame: int,
    rotation_euler: list[float],
    action_name: str | None = None,
) -> dict:
    obj = _require_object(armature_name, bpy.types.Armature)
    pose_bone = _resolve_pose_bone(obj, bone_name)

    if action_name:
        set_active_action(armature_name=armature_name, action_name=action_name)

    if obj.animation_data is None or obj.animation_data.action is None:
        raise ValueError(f"Armature '{armature_name}' has no active action. Use create_action + set_active_action.")

    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="POSE")
    pose_bone.rotation_mode = "XYZ"
    pose_bone.rotation_euler = Euler(rotation_euler, "XYZ")

    bpy.context.scene.frame_set(int(frame))
    pose_bone.keyframe_insert(data_path="rotation_euler", frame=int(frame))

    return {
        "armature": armature_name,
        "bone": bone_name,
        "frame": int(frame),
        "rotation_euler": rotation_euler,
        "action": obj.animation_data.action.name,
    }


@register_command("set_action_loop_mode")
def set_action_loop_mode(action_name: str, loop_mode: str = "REPEAT") -> dict:
    action = _get_action(action_name)
    mapping = {
        "REPEAT": "REPEAT",
        "CLAMP": "CLAMP",
        "PING_PONG": "MIRROR",
        "MIRROR": "MIRROR",
    }
    key = loop_mode.upper()
    if key not in mapping:
        raise ValueError(f"Unknown loop_mode '{loop_mode}'. Use REPEAT, CLAMP, or PING_PONG.")
    action.use_cyclic = key == "REPEAT"
    return {"action": action.name, "use_cyclic": action.use_cyclic, "loop_mode": key}
