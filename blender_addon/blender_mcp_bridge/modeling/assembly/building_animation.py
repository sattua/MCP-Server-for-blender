from __future__ import annotations

import bpy

from blender_mcp_bridge.modeling.assembly.gather_drone_animation import _set_rotation_keyframes, _smooth
from blender_mcp_bridge.modeling.assembly.vehicle_animation import _ensure_action


def create_building_idle_action(whirly_pivot_names: tuple[str, ...], frame_end: int = 24) -> bpy.types.Action:
    """Looping idle: roof whirlybird rotors spin on Z."""
    action = _ensure_action("idle")
    frames = [1, frame_end // 2, frame_end]

    for index, pivot_name in enumerate(whirly_pivot_names):
        pivot = bpy.data.objects.get(pivot_name)
        if pivot is None:
            continue
        direction = 1.0 if index % 2 == 0 else -1.0
        _set_rotation_keyframes(
            pivot,
            frames,
            [
                (0.0, 0.0, 0.0),
                (0.0, 0.0, direction * 3.14159265),
                (0.0, 0.0, direction * 6.2831853),
            ],
            action,
        )

    _smooth(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action
