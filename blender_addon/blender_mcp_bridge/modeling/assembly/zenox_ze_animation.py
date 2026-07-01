from __future__ import annotations

import math

import bpy

from blender_mcp_bridge.action_utils import iter_action_fcurves
from blender_mcp_bridge.modeling.assembly.gather_drone_animation import (
    _set_location_keyframes,
    _set_rotation_keyframes,
    _smooth,
)
from blender_mcp_bridge.modeling.assembly.vehicle_animation import _ensure_action


def _tail_phase(index: int, total: int) -> float:
    return index * (2.0 * math.pi / total)


def _animate_tails(
    action: bpy.types.Action,
    tail_names: tuple[str, ...],
    frames: list[int],
    amplitude: float,
    phase_speed: float,
) -> None:
    total = len(tail_names)
    for index, name in enumerate(tail_names):
        tail = bpy.data.objects.get(name)
        if tail is None:
            continue
        phase = _tail_phase(index, total)
        rotations: list[tuple[float, float, float]] = []
        for frame in frames:
            t = (frame - 1) / max(frames[-1] - 1, 1)
            wave = math.sin(t * math.pi * 2.0 * phase_speed + phase)
            sway = math.cos(t * math.pi * 2.0 * phase_speed + phase * 0.7)
            rotations.append((amplitude * wave, 0.0, amplitude * 0.55 * sway))
        _set_rotation_keyframes(tail, frames, rotations, action)


def create_ze_idle_action(body_name: str, tail_names: tuple[str, ...]) -> bpy.types.Action:
    action = _ensure_action("idle")
    frames = [1, 12, 24]

    body = bpy.data.objects.get(body_name)
    if body is not None:
        _set_rotation_keyframes(
            body,
            frames,
            [(0.04, 0.0, 0.06), (0.06, 0.0, -0.06), (0.04, 0.0, 0.06)],
            action,
        )
        _set_location_keyframes(
            body,
            frames,
            [(0.0, 0.0, 0.0), (0.0, 0.02, 0.03), (0.0, 0.0, 0.0)],
            action,
        )

    _animate_tails(action, tail_names, frames, amplitude=0.22, phase_speed=1.0)
    _smooth(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action


def create_ze_walk_action(
    body_name: str,
    tail_names: tuple[str, ...],
    frame_end: int = 24,
) -> bpy.types.Action:
    """Sperm-like swim: body surges and many tails whip in offset waves."""
    action = _ensure_action("walk")
    frames = list(range(1, frame_end + 1, 3))
    if frames[-1] != frame_end:
        frames.append(frame_end)

    body = bpy.data.objects.get(body_name)
    if body is not None:
        rotations: list[tuple[float, float, float]] = []
        offsets: list[tuple[float, float, float]] = []
        for frame in frames:
            t = (frame - 1) / max(frame_end - 1, 1)
            roll = math.sin(t * math.pi * 2.0) * 0.14
            pitch = math.sin(t * math.pi * 4.0) * 0.08
            surge = math.sin(t * math.pi * 2.0) * 0.06
            bob = abs(math.sin(t * math.pi * 2.0)) * 0.04
            rotations.append((pitch, 0.0, roll))
            offsets.append((0.0, surge, bob))
        _set_rotation_keyframes(body, frames, rotations, action)
        _set_location_keyframes(body, frames, offsets, action)

    _animate_tails(action, tail_names, frames, amplitude=0.55, phase_speed=2.2)
    _smooth(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action


def create_ze_harvest_action(
    body_name: str,
    harvest_name: str,
    tail_names: tuple[str, ...],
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
                (0.08, 0.0, 0.05),
                (0.16, 0.0, -0.04),
                (0.12, 0.0, 0.06),
                (0.16, 0.0, -0.04),
                (0.08, 0.0, 0.05),
            ],
            action,
        )
        _set_location_keyframes(
            body,
            frames,
            [
                (0.0, 0.0, 0.0),
                (0.0, 0.04, -0.02),
                (0.0, 0.08, -0.04),
                (0.0, 0.04, -0.02),
                (0.0, 0.0, 0.0),
            ],
            action,
        )

    harvest = bpy.data.objects.get(harvest_name)
    if harvest is not None:
        _set_location_keyframes(
            harvest,
            frames,
            [
                (0.0, 0.0, 0.0),
                (0.0, 0.06, 0.0),
                (0.0, 0.12, 0.0),
                (0.0, 0.06, 0.0),
                (0.0, 0.0, 0.0),
            ],
            action,
        )

    _animate_tails(action, tail_names, list(range(1, frame_end + 1, 2)), amplitude=0.72, phase_speed=3.0)
    _smooth(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action
