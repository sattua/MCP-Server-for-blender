from __future__ import annotations

import bpy
from mathutils import Vector

from blender_mcp_bridge.action_utils import iter_action_fcurves
from blender_mcp_bridge.commands.registry import register_command
from blender_mcp_bridge.config import load_bridge_config


def _mesh_world_height(obj: bpy.types.Object) -> float:
    if obj.type != "MESH" or obj.data is None:
        return 0.0

    world_corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    ys = [corner.y for corner in world_corners]
    zs = [corner.z for corner in world_corners]
    # Blender Z-up; use max dimension as height hint
    height_z = max(zs) - min(zs)
    height_y = max(ys) - min(ys)
    return max(height_z, height_y)


@register_command("validate_scene_scale")
def validate_scene_scale(reference_object: str | None = None) -> dict:
    config = load_bridge_config()
    target = float(config.get("summit_conventions", {}).get("unit_height_m", 1.6))
    tolerance = 0.35

    if reference_object:
        obj = bpy.data.objects.get(reference_object)
        if obj is None:
            raise ValueError(f"Object '{reference_object}' not found")
        height = _mesh_world_height(obj)
        meshes = [{"name": obj.name, "height_m": round(height, 3)}]
    else:
        meshes = []
        for obj in bpy.data.objects:
            if obj.type != "MESH":
                continue
            height = _mesh_world_height(obj)
            if height <= 0.01:
                continue
            meshes.append({"name": obj.name, "height_m": round(height, 3)})

        meshes.sort(key=lambda item: item["height_m"], reverse=True)
        height = meshes[0]["height_m"] if meshes else 0.0

    delta = abs(height - target)
    ok = delta <= tolerance
    return {
        "ok": ok,
        "target_height_m": target,
        "measured_height_m": round(height, 3),
        "delta_m": round(delta, 3),
        "meshes_sampled": meshes[:10],
        "message": "Scale looks OK for Summit infantry."
        if ok
        else f"Height differs from target {target}m by {delta:.2f}m. Adjust scale in Blender.",
    }


@register_command("validate_action_root_motion")
def validate_action_root_motion(action_name: str, root_bone: str = "Hips") -> dict:
    action = bpy.data.actions.get(action_name)
    if action is None:
        raise ValueError(f"Action '{action_name}' not found")

    location_curves = []
    has_root_motion = False
    for fcurve in iter_action_fcurves(action):
        if fcurve.data_path.endswith("location") and root_bone in fcurve.data_path:
            values = [keyframe.co.y for keyframe in fcurve.keyframe_points]
            delta = max(values) - min(values) if values else 0.0
            location_curves.append(
                {
                    "data_path": fcurve.data_path,
                    "array_index": fcurve.array_index,
                    "keyframe_count": len(fcurve.keyframe_points),
                    "value_delta": round(delta, 6),
                }
            )
            if delta > 1e-4:
                has_root_motion = True

    return {
        "ok": not has_root_motion,
        "action": action_name,
        "root_bone": root_bone,
        "location_curves": location_curves,
        "message": "No root translation keyframes detected (good for in-place walk)."
        if not has_root_motion
        else "Root bone has location keyframes — remove for RTS in-place locomotion.",
    }
