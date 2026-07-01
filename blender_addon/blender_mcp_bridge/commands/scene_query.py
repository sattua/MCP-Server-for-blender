from __future__ import annotations

import bpy

from blender_mcp_bridge.commands.registry import register_command


def _require_object(name: str, object_type: type | None = None) -> bpy.types.Object:
    obj = bpy.data.objects.get(name)
    if obj is None:
        names = [o.name for o in bpy.data.objects][:20]
        raise ValueError(f"Object '{name}' not found. Examples: {names}")
    if object_type is not None and not isinstance(obj.data, object_type):
        raise ValueError(f"Object '{name}' is not {object_type.__name__}")
    return obj


@register_command("ping")
def ping() -> dict:
    return {
        "blender_version": bpy.app.version_string,
        "file": bpy.data.filepath or "(unsaved)",
        "frame": bpy.context.scene.frame_current,
    }


@register_command("scene_information")
def scene_information() -> dict:
    scene = bpy.context.scene
    return {
        "file": bpy.data.filepath or "(unsaved)",
        "frame_start": scene.frame_start,
        "frame_end": scene.frame_end,
        "frame_current": scene.frame_current,
        "fps": scene.render.fps,
        "object_count": len(bpy.data.objects),
        "mesh_count": sum(1 for o in bpy.data.objects if o.type == "MESH"),
        "armature_count": sum(1 for o in bpy.data.objects if o.type == "ARMATURE"),
        "action_count": len(bpy.data.actions),
        "material_count": len(bpy.data.materials),
    }


@register_command("list_objects")
def list_objects(filter_type: str = "ALL") -> dict:
    filter_type = filter_type.upper()
    objects = []
    for obj in bpy.data.objects:
        if filter_type != "ALL" and obj.type != filter_type:
            continue
        objects.append(
            {
                "name": obj.name,
                "type": obj.type,
                "parent": obj.parent.name if obj.parent else None,
            }
        )
    return {"objects": objects, "count": len(objects)}


@register_command("list_armatures")
def list_armatures() -> dict:
    armatures = []
    for obj in bpy.data.objects:
        if obj.type != "ARMATURE":
            continue
        bone_count = len(obj.data.bones) if obj.data else 0
        armatures.append({"name": obj.name, "bone_count": bone_count})
    return {"armatures": armatures}


@register_command("list_bones")
def list_bones(armature_name: str) -> dict:
    obj = _require_object(armature_name, bpy.types.Armature)
    bones = [bone.name for bone in obj.data.bones]
    return {"armature": armature_name, "bones": bones, "count": len(bones)}


@register_command("list_actions")
def list_actions() -> dict:
    actions = []
    for action in bpy.data.actions:
        frame_range = action.frame_range
        actions.append(
            {
                "name": action.name,
                "frame_start": float(frame_range[0]),
                "frame_end": float(frame_range[1]),
            }
        )
    return {"actions": actions, "count": len(actions)}


@register_command("get_object_transform")
def get_object_transform(object_name: str) -> dict:
    obj = _require_object(object_name)
    return {
        "name": obj.name,
        "location": list(obj.location),
        "rotation_euler": list(obj.rotation_euler),
        "scale": list(obj.scale),
    }
