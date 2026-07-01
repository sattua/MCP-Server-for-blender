from __future__ import annotations

import bpy
from mathutils import Euler

from blender_mcp_bridge.action_utils import iter_action_fcurves


def _ensure_action(name: str) -> bpy.types.Action:
    action = bpy.data.actions.get(name)
    if action is None:
        action = bpy.data.actions.new(name=name)
    return action


def _set_object_rotation_keyframes(
    obj: bpy.types.Object,
    frames: list[int],
    rotations: list[tuple[float, float, float]],
    action: bpy.types.Action,
) -> None:
    if len(frames) != len(rotations):
        raise ValueError("frames and rotations must have the same length")

    if obj.animation_data is None:
        obj.animation_data_create()
    obj.animation_data.action = action

    for frame, rot in zip(frames, rotations, strict=True):
        obj.rotation_mode = "XYZ"
        obj.rotation_euler = Euler(rot, "XYZ")
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def create_harvester_idle_action(pivot_names: tuple[str, ...]) -> bpy.types.Action:
    action = _ensure_action("idle")
    rest = (0.0, 0.0, 0.0)
    for name in pivot_names:
        obj = bpy.data.objects.get(name)
        if obj is not None:
            _set_object_rotation_keyframes(obj, [1], [rest], action)
    action.use_fake_user = True
    return action


def create_harvester_harvest_action(pivot_names: tuple[str, ...]) -> bpy.types.Action:
    action = _ensure_action("harvest")
    rest = (0.0, 0.0, 0.0)
    raised = (-0.35, 0.0, 0.0)
    scoop = (-0.55, 0.15, 0.0)
    bucket_down = (0.45, 0.0, 0.0)
    bucket_scoop = (0.75, 0.0, 0.0)
    frames = [1, 12, 24, 36, 48]

    arm_l = bpy.data.objects[pivot_names[0]]
    arm_r = bpy.data.objects[pivot_names[1]]
    bucket = bpy.data.objects[pivot_names[2]]

    _set_object_rotation_keyframes(arm_l, frames, [rest, raised, scoop, raised, rest], action)
    _set_object_rotation_keyframes(arm_r, frames, [rest, raised, scoop, raised, rest], action)
    _set_object_rotation_keyframes(
        bucket,
        frames,
        [rest, bucket_down, bucket_scoop, bucket_down, rest],
        action,
    )

    for fcurve in iter_action_fcurves(action):
        for kp in fcurve.keyframe_points:
            kp.interpolation = "BEZIER"

    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action
