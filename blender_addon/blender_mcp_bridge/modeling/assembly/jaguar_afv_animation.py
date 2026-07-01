from __future__ import annotations

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.action_utils import iter_action_fcurves
from blender_mcp_bridge.modeling.assembly.vehicle_animation import _ensure_action


def _set_rotation_keyframes(
    obj: bpy.types.Object,
    frames: list[int],
    rotations: list[tuple[float, float, float]],
    action: bpy.types.Action,
) -> None:
    if obj.animation_data is None:
        obj.animation_data_create()
    obj.animation_data.action = action
    for frame, rot in zip(frames, rotations, strict=True):
        obj.rotation_mode = "XYZ"
        obj.rotation_euler = Euler(rot, "XYZ")
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def _set_location_keyframes(
    obj: bpy.types.Object,
    frames: list[int],
    offsets: list[tuple[float, float, float]],
    action: bpy.types.Action,
) -> None:
    if obj.animation_data is None:
        obj.animation_data_create()
    obj.animation_data.action = action
    base = obj.location.copy()
    for frame, offset in zip(frames, offsets, strict=True):
        obj.location = base + Vector(offset)
        obj.keyframe_insert(data_path="location", frame=frame)


def _smooth(action: bpy.types.Action) -> None:
    for fcurve in iter_action_fcurves(action):
        for kp in fcurve.keyframe_points:
            kp.interpolation = "BEZIER"


def create_jaguar_afv_idle_action(body_pivot_name: str) -> bpy.types.Action:
    action = _ensure_action("idle")
    body = bpy.data.objects.get(body_pivot_name)
    if body is not None:
        _set_rotation_keyframes(
            body,
            [1, 16, 32],
            [(0.0, 0.0, 0.0), (0.008, 0.0, 0.0), (0.0, 0.0, 0.0)],
            action,
        )
    _smooth(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action


def create_jaguar_afv_walk_action(body_pivot_name: str) -> bpy.types.Action:
    action = _ensure_action("walk")
    body = bpy.data.objects.get(body_pivot_name)
    frames = [1, 8, 16, 24, 32, 40, 48]
    if body is not None:
        _set_location_keyframes(
            body,
            frames,
            [
                (0.0, 0.0, 0.0),
                (0.0, 0.0, 0.025),
                (0.0, 0.0, 0.0),
                (0.0, 0.0, 0.025),
                (0.0, 0.0, 0.0),
                (0.0, 0.0, 0.025),
                (0.0, 0.0, 0.0),
            ],
            action,
        )
        _set_rotation_keyframes(
            body,
            frames,
            [
                (0.0, 0.0, 0.0),
                (0.012, 0.0, 0.008),
                (0.0, 0.0, 0.0),
                (-0.012, 0.0, -0.008),
                (0.0, 0.0, 0.0),
                (0.012, 0.0, 0.008),
                (0.0, 0.0, 0.0),
            ],
            action,
        )
    _smooth(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action
