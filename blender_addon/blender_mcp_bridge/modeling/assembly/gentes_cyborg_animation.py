from __future__ import annotations

import bpy

from blender_mcp_bridge.modeling.assembly.infantry_animation import (
    _ensure_action,
    _set_object_rotation_keyframes,
    _smooth_action,
)


def create_cyborg_idle_action(body_name: str) -> bpy.types.Action:
    """Heavy idle sway — weight shifts on hydraulic legs."""
    action = _ensure_action("idle")
    body = bpy.data.objects.get(body_name)
    if body is not None:
        _set_object_rotation_keyframes(
            body,
            [1, 10, 20, 30],
            [
                (0.04, 0.0, 0.02),
                (0.06, 0.0, -0.02),
                (0.04, 0.0, 0.02),
                (0.05, 0.0, 0.0),
            ],
            action,
        )
    _smooth_action(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action


def create_cyborg_walk_action(
    leg_left_name: str,
    leg_right_name: str,
    body_name: str,
    arm_left_name: str,
    arm_right_name: str,
    frame_end: int = 28,
) -> bpy.types.Action:
    """Long-legged stomping gait with counter-swinging arms."""
    action = _ensure_action("walk")
    quarter = frame_end // 4
    mid = frame_end // 2
    three_quarter = (frame_end * 3) // 4
    frames = [1, quarter, mid, three_quarter, frame_end]

    leg_l = bpy.data.objects[leg_left_name]
    leg_r = bpy.data.objects[leg_right_name]
    body = bpy.data.objects.get(body_name)
    arm_l = bpy.data.objects.get(arm_left_name)
    arm_r = bpy.data.objects.get(arm_right_name)

    swing_fwd = (0.62, 0.0, 0.0)
    swing_mid_fwd = (0.28, 0.0, 0.0)
    rest = (0.0, 0.0, 0.0)
    swing_back = (-0.55, 0.0, 0.0)
    swing_mid_back = (-0.24, 0.0, 0.0)

    _set_object_rotation_keyframes(
        leg_l,
        frames,
        [swing_fwd, swing_mid_fwd, rest, swing_mid_back, swing_back],
        action,
    )
    _set_object_rotation_keyframes(
        leg_r,
        frames,
        [swing_back, swing_mid_back, rest, swing_mid_fwd, swing_fwd],
        action,
    )

    if body is not None:
        _set_object_rotation_keyframes(
            body,
            frames,
            [
                (0.04, 0.03, 0.0),
                (0.07, -0.02, 0.0),
                (0.05, 0.0, 0.0),
                (0.07, 0.02, 0.0),
                (0.04, -0.03, 0.0),
            ],
            action,
        )

    arm_swing_fwd = (0.22, 0.0, 0.12)
    arm_swing_back = (-0.18, 0.0, -0.1)
    if arm_l is not None:
        _set_object_rotation_keyframes(
            arm_l,
            frames,
            [arm_swing_back, arm_swing_back, rest, arm_swing_fwd, arm_swing_fwd],
            action,
        )
    if arm_r is not None:
        _set_object_rotation_keyframes(
            arm_r,
            frames,
            [arm_swing_fwd, arm_swing_fwd, rest, arm_swing_back, arm_swing_back],
            action,
        )

    _smooth_action(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = True
    return action


def create_cyborg_attack_action(
    gun_name: str,
    body_name: str,
    arm_right_name: str,
    frame_end: int = 20,
) -> bpy.types.Action:
    """Minigun burst — repeated recoil on gun, arm, and torso."""
    action = _ensure_action("attack")
    gun = bpy.data.objects.get(gun_name)
    body = bpy.data.objects.get(body_name)
    arm_r = bpy.data.objects.get(arm_right_name)
    frames = [1, 3, 5, 7, 10, frame_end]
    rest = (0.0, 0.0, 0.0)
    recoil = (-0.22, 0.0, 0.0)
    micro = (-0.1, 0.0, 0.0)
    body_hit = (0.1, 0.0, 0.0)
    arm_kick = (0.08, 0.0, 0.05)

    if gun is not None:
        _set_object_rotation_keyframes(
            gun,
            frames,
            [rest, recoil, micro, recoil, micro, rest],
            action,
        )
    if arm_r is not None:
        _set_object_rotation_keyframes(
            arm_r,
            frames,
            [rest, arm_kick, rest, arm_kick, rest, rest],
            action,
        )
    if body is not None:
        _set_object_rotation_keyframes(
            body,
            frames,
            [rest, body_hit, rest, body_hit, rest, rest],
            action,
        )

    _smooth_action(action)
    action.use_fake_user = True
    if hasattr(action, "use_cyclic"):
        action.use_cyclic = False
    return action
