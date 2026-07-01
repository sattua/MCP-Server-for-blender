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


def _smooth_action(action: bpy.types.Action) -> None:
    for fcurve in iter_action_fcurves(action):
        for kp in fcurve.keyframe_points:
            kp.interpolation = "BEZIER"


def create_infantry_idle_action(body_name: str) -> bpy.types.Action:
    action = _ensure_action("idle")
    body = bpy.data.objects.get(body_name)
    if body is not None:
        _set_object_rotation_keyframes(
            body,
            [1, 12, 24],
            [(0.06, 0.0, 0.0), (0.04, 0.0, 0.0), (0.06, 0.0, 0.0)],
            action,
        )
    _smooth_action(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action


def create_infantry_walk_action(
    leg_left_name: str,
    leg_right_name: str,
    body_name: str,
    frame_end: int = 22,
) -> bpy.types.Action:
    action = _ensure_action("walk")
    mid = frame_end // 2
    frames = [1, mid, frame_end]

    leg_l = bpy.data.objects[leg_left_name]
    leg_r = bpy.data.objects[leg_right_name]
    body = bpy.data.objects.get(body_name)

    swing_fwd = (0.42, 0.0, 0.0)
    swing_back = (-0.38, 0.0, 0.0)
    rest = (0.0, 0.0, 0.0)

    _set_object_rotation_keyframes(leg_l, frames, [swing_fwd, rest, swing_back], action)
    _set_object_rotation_keyframes(leg_r, frames, [swing_back, rest, swing_fwd], action)

    if body is not None:
        _set_object_rotation_keyframes(
            body,
            frames,
            [(0.05, 0.0, 0.0), (0.08, 0.0, 0.0), (0.05, 0.0, 0.0)],
            action,
        )

    _smooth_action(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action


def create_infantry_attack_action(gun_name: str, body_name: str, frame_end: int = 24) -> bpy.types.Action:
    action = _ensure_action("attack")
    gun = bpy.data.objects.get(gun_name)
    body = bpy.data.objects.get(body_name)
    frames = [1, 4, 8, frame_end]
    recoil = (-0.18, 0.0, 0.0)
    rest = (0.0, 0.0, 0.0)
    body_recoil = (0.08, 0.0, 0.0)

    if gun is not None:
        _set_object_rotation_keyframes(gun, frames, [rest, recoil, rest, rest], action)
    if body is not None:
        _set_object_rotation_keyframes(body, frames, [rest, body_recoil, rest, rest], action)

    _smooth_action(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = False
    return action
