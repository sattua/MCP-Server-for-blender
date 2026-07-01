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


def create_gather_drone_idle_action(body_name: str, prop_names: tuple[str, ...]) -> bpy.types.Action:
    action = _ensure_action("idle")
    body = bpy.data.objects.get(body_name)
    if body is not None:
        _set_rotation_keyframes(
            body,
            [1, 12, 24],
            [(0.02, 0.0, 0.01), (0.04, 0.0, -0.01), (0.02, 0.0, 0.01)],
            action,
        )

    spin_frames = [1, 8, 16, 24]
    for name in prop_names:
        prop = bpy.data.objects.get(name)
        if prop is None:
            continue
        _set_rotation_keyframes(
            prop,
            spin_frames,
            [(0.0, 0.0, 0.0), (0.0, 0.0, 1.6), (0.0, 0.0, 3.2), (0.0, 0.0, 4.8)],
            action,
        )

    _smooth(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action


def create_gather_drone_harvest_action(
    body_name: str,
    suction_name: str,
    prop_names: tuple[str, ...],
    frame_end: int = 32,
) -> bpy.types.Action:
    action = _ensure_action("harvest")
    quarter = frame_end // 4
    mid = frame_end // 2
    three_quarter = (frame_end * 3) // 4
    frames = [1, quarter, mid, three_quarter, frame_end]

    body = bpy.data.objects.get(body_name)
    if body is not None:
        _set_rotation_keyframes(
            body,
            frames,
            [
                (0.03, 0.0, 0.02),
                (0.06, 0.02, -0.02),
                (0.04, -0.02, 0.02),
                (0.06, 0.02, -0.02),
                (0.03, 0.0, 0.02),
            ],
            action,
        )

    suction = bpy.data.objects.get(suction_name)
    if suction is not None:
        _set_location_keyframes(
            suction,
            frames,
            [
                (0.0, 0.0, 0.0),
                (0.0, 0.0, -0.08),
                (0.0, 0.0, -0.18),
                (0.0, 0.0, -0.08),
                (0.0, 0.0, 0.0),
            ],
            action,
        )

    spin_frames = list(range(1, frame_end + 1, 4))
    spin_rots = [(0.0, 0.0, index * 1.4) for index in range(len(spin_frames))]
    for name in prop_names:
        prop = bpy.data.objects.get(name)
        if prop is None:
            continue
        _set_rotation_keyframes(prop, spin_frames, spin_rots, action)

    _smooth(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action
