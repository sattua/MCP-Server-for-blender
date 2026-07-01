from __future__ import annotations

from typing import Iterator

import bpy


def get_action_channelbag(action: bpy.types.Action, slot_index: int = 0):
    if not action.layers:
        raise ValueError(f"Action '{action.name}' has no layers")
    strip = action.layers[0].strips[0]
    slot = action.slots[slot_index]
    return strip.channelbag(slot)


def iter_action_fcurves(action: bpy.types.Action) -> Iterator[bpy.types.FCurve]:
    for slot_index in range(len(action.slots)):
        channelbag = get_action_channelbag(action, slot_index)
        yield from channelbag.fcurves


def remap_action_bone_prefix(action: bpy.types.Action, old_prefix: str, new_prefix: str) -> int:
    remapped = 0
    channelbag = get_action_channelbag(action)
    to_remove: list[bpy.types.FCurve] = []

    for fcurve in channelbag.fcurves:
        if old_prefix not in fcurve.data_path:
            to_remove.append(fcurve)
            continue
        fcurve.data_path = fcurve.data_path.replace(old_prefix, new_prefix, 1)
        remapped += 1

    for fcurve in to_remove:
        channelbag.fcurves.remove(fcurve)

    return remapped


def strip_bone_location(action: bpy.types.Action, bone_name: str) -> dict:
    locked_axes: list[int] = []
    channelbag = get_action_channelbag(action)

    for fcurve in channelbag.fcurves:
        if bone_name not in fcurve.data_path or not fcurve.data_path.endswith("location"):
            continue
        if not fcurve.keyframe_points:
            continue
        base_value = fcurve.keyframe_points[0].co.y
        for keyframe in fcurve.keyframe_points:
            keyframe.co.y = base_value
            keyframe.handle_left.y = base_value
            keyframe.handle_right.y = base_value
        locked_axes.append(fcurve.array_index)

    return {"bone": bone_name, "locked_location_axes": locked_axes}


def create_static_action_from_action(
    source: bpy.types.Action,
    name: str,
    frame_end: int = 24,
) -> bpy.types.Action:
    static = source.copy()
    static.name = name
    channelbag = get_action_channelbag(static)

    for fcurve in channelbag.fcurves:
        if not fcurve.keyframe_points:
            continue
        value = fcurve.keyframe_points[0].co.y
        fcurve.keyframe_points.clear()
        fcurve.keyframe_points.insert(1, value)
        fcurve.keyframe_points.insert(int(frame_end), value)

    static.use_cyclic = True
    static.use_fake_user = True
    return static


def remove_action_if_exists(name: str) -> bool:
    action = bpy.data.actions.get(name)
    if action is None:
        return False
    bpy.data.actions.remove(action)
    return True


def delete_imported_objects(imported_names: set[str]) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for name in imported_names:
        obj = bpy.data.objects.get(name)
        if obj is not None:
            obj.select_set(True)
    if bpy.context.selected_objects:
        bpy.ops.object.delete()


def _apply_euler_offset(
    pose_bone: bpy.types.PoseBone,
    base_quaternion,
    delta_xyz: tuple[float, float, float],
):
    from mathutils import Euler

    offset = Euler(delta_xyz, "XYZ").to_quaternion()
    return base_quaternion @ offset


# Tuned on riflemen rig: rifle cylinder parented to RightHand, barrel aligned to world +Y.
RIFLE_AIM_BONE_QUATERNIONS: dict[str, tuple[float, float, float, float]] = {
    "mixamorig1:RightArm": (0.90003, 0.39249, -0.13192, 0.136),
    "mixamorig1:RightForeArm": (0.50233, -0.46325, 0.28516, -0.67212),
    "mixamorig1:RightHand": (0.86649, 0.44026, 0.20673, -0.11239),
    "mixamorig1:LeftArm": (0.67074, 0.59326, 0.32248, 0.30684),
    "mixamorig1:LeftForeArm": (0.96797, -0.01071, -0.00666, 0.25074),
    "mixamorig1:Spine2": (0.9962, 0.08237, -0.01462, 0.02417),
    "mixamorig1:Spine1": (0.99796, 0.04982, 0.03695, 0.01513),
}


def _capture_rest_pose(armature: bpy.types.Object, root_bone: str):
    from mathutils import Vector

    if armature.animation_data is None:
        armature.animation_data_create()
    armature.animation_data.action = None
    bpy.context.view_layer.update()

    base_rotations = {
        bone.name: bone.rotation_quaternion.copy() for bone in armature.pose.bones
    }
    root = armature.pose.bones.get(root_bone)
    base_location = root.location.copy() if root is not None else Vector((0.0, 0.0, 0.0))
    return base_rotations, base_location, root


def _build_rifle_aim_pose(
    armature: bpy.types.Object,
    rest_rotations: dict,
    bone_prefix: str = "mixamorig1:",
) -> dict:
    from mathutils import Quaternion

    aim_pose = dict(rest_rotations)
    for bone_name, quaternion in RIFLE_AIM_BONE_QUATERNIONS.items():
        if bone_name in aim_pose:
            aim_pose[bone_name] = Quaternion(quaternion)

    head_name = f"{bone_prefix}Head"
    if head_name in aim_pose:
        dummy_bone = armature.pose.bones.get(head_name)
        aim_pose[head_name] = _apply_euler_offset(
            dummy_bone,
            aim_pose[head_name],
            (0.0, 0.04, 0.0),
        )

    return aim_pose


def _capture_pose_base(
    armature: bpy.types.Object,
    source_action: bpy.types.Action,
    source_frame: int,
    root_bone: str,
):
    from mathutils import Vector

    if armature.animation_data is None:
        armature.animation_data_create()

    animation_data = armature.animation_data
    animation_data.action = source_action
    if source_action.slots:
        animation_data.action_slot = source_action.slots[0]

    scene = bpy.context.scene
    scene.frame_set(int(source_frame))
    bpy.context.view_layer.update()

    base_rotations = {
        bone.name: bone.rotation_quaternion.copy() for bone in armature.pose.bones
    }
    root = armature.pose.bones.get(root_bone)
    base_location = root.location.copy() if root is not None else Vector((0.0, 0.0, 0.0))
    return base_rotations, base_location, root


def _create_keyframed_pose_action(
    armature: bpy.types.Object,
    name: str,
    base_rotations: dict,
    base_location,
    root_bone: str,
    key_frames: list[int],
    bone_offsets: dict[int, dict[str, tuple[float, float, float]]],
    cyclic: bool,
) -> bpy.types.Action:
    root = armature.pose.bones.get(root_bone)
    remove_action_if_exists(name)
    action = bpy.data.actions.new(name=name)
    armature.animation_data.action = action

    bpy.context.view_layer.objects.active = armature
    if armature.mode != "POSE":
        bpy.ops.object.mode_set(mode="POSE")

    for frame in key_frames:
        offsets = bone_offsets.get(frame, {})
        for bone in armature.pose.bones:
            base_quaternion = base_rotations[bone.name]
            delta = offsets.get(bone.name, (0.0, 0.0, 0.0))
            if delta == (0.0, 0.0, 0.0):
                bone.rotation_quaternion = base_quaternion
            else:
                bone.rotation_quaternion = _apply_euler_offset(bone, base_quaternion, delta)
            bone.keyframe_insert(data_path="rotation_quaternion", frame=frame)

        if root is not None:
            root.location = base_location
            root.keyframe_insert(data_path="location", frame=frame)

    action.use_cyclic = cyclic
    action.use_fake_user = True
    return action


def _bone_prefix(root_bone: str) -> str:
    return root_bone.rsplit(":", 1)[0] + ":" if ":" in root_bone else ""


def create_natural_idle_action(
    armature: bpy.types.Object,
    source_action: bpy.types.Action,
    name: str = "idle",
    source_frame: int = 1,
    frame_end: int = 48,
    root_bone: str = "mixamorig1:Hips",
) -> bpy.types.Action:
    """Breathing / weight-shift idle loop from a source pose, in place."""
    base_rotations, base_location, _root = _capture_pose_base(
        armature, source_action, source_frame, root_bone
    )

    frame_end = int(frame_end)
    key_frames = sorted(
        {1, int(frame_end * 0.25), int(frame_end * 0.5), int(frame_end * 0.75), frame_end}
    )
    rest_frame, inhale_frame, exhale_frame, sway_frame, loop_frame = (
        key_frames[0],
        key_frames[1],
        key_frames[2],
        key_frames[3],
        key_frames[-1],
    )

    bone_prefix = _bone_prefix(root_bone)
    bone_offsets: dict[int, dict[str, tuple[float, float, float]]] = {
        rest_frame: {},
        inhale_frame: {
            f"{bone_prefix}Spine2": (-0.05, 0.0, 0.0),
            f"{bone_prefix}Spine1": (-0.028, 0.0, 0.0),
            f"{bone_prefix}Spine": (-0.014, 0.0, 0.0),
            f"{bone_prefix}LeftArm": (0.0, 0.0, 0.012),
            f"{bone_prefix}RightArm": (0.0, 0.0, -0.012),
            f"{bone_prefix}Head": (-0.012, 0.0, 0.0),
        },
        exhale_frame: {
            f"{bone_prefix}Spine2": (0.022, 0.0, 0.0),
            f"{bone_prefix}Spine1": (0.012, 0.0, 0.0),
            f"{bone_prefix}Spine": (0.006, 0.0, 0.0),
            f"{bone_prefix}LeftArm": (0.0, 0.0, -0.009),
            f"{bone_prefix}RightArm": (0.0, 0.0, 0.009),
        },
        sway_frame: {
            f"{bone_prefix}Spine2": (-0.022, 0.008, 0.0),
            f"{bone_prefix}Spine1": (-0.012, 0.004, 0.0),
            root_bone: (0.0, 0.006, 0.0),
            f"{bone_prefix}Head": (0.0, 0.015, 0.0),
        },
        loop_frame: {},
    }

    return _create_keyframed_pose_action(
        armature=armature,
        name=name,
        base_rotations=base_rotations,
        base_location=base_location,
        root_bone=root_bone,
        key_frames=key_frames,
        bone_offsets=bone_offsets,
        cyclic=True,
    )


def create_rifle_attack_action(
    armature: bpy.types.Object,
    name: str = "attack",
    frame_end: int = 24,
    root_bone: str = "mixamorig1:Hips",
    source_action: bpy.types.Action | None = None,
    source_frame: int = 1,
) -> bpy.types.Action:
    """Rifle fire: raised aim pose (+Y forward), recoil, recover. In place."""
    _ = source_action, source_frame  # legacy args ignored; pose uses built-in aim

    rest_rotations, base_location, _root = _capture_rest_pose(armature, root_bone)
    aim_pose = _build_rifle_aim_pose(armature, rest_rotations, _bone_prefix(root_bone))

    frame_end = int(frame_end)
    pre_fire = max(2, int(frame_end * 0.12))
    fire_frame = max(4, int(frame_end * 0.22))
    recoil_hold = max(6, int(frame_end * 0.33))
    recover = max(10, int(frame_end * 0.58))
    key_frames = sorted({1, pre_fire, fire_frame, recoil_hold, recover, frame_end})

    bone_prefix = _bone_prefix(root_bone)
    bone_offsets: dict[int, dict[str, tuple[float, float, float]]] = {
        1: {},
        pre_fire: {
            f"{bone_prefix}RightArm": (-0.015, 0.0, 0.0),
            f"{bone_prefix}RightForeArm": (0.02, 0.0, 0.0),
        },
        fire_frame: {
            f"{bone_prefix}RightArm": (0.07, 0.0, 0.012),
            f"{bone_prefix}RightForeArm": (-0.055, 0.012, 0.0),
            f"{bone_prefix}RightHand": (-0.04, 0.0, 0.01),
            f"{bone_prefix}Spine2": (-0.03, 0.0, 0.0),
            f"{bone_prefix}Spine1": (-0.015, 0.0, 0.0),
            f"{bone_prefix}Head": (-0.012, 0.0, 0.0),
        },
        recoil_hold: {
            f"{bone_prefix}RightArm": (0.05, 0.0, 0.008),
            f"{bone_prefix}RightForeArm": (-0.04, 0.008, 0.0),
            f"{bone_prefix}RightHand": (-0.03, 0.0, 0.008),
            f"{bone_prefix}Spine2": (-0.02, 0.0, 0.0),
        },
        recover: {
            f"{bone_prefix}RightArm": (-0.01, 0.0, 0.0),
            f"{bone_prefix}RightForeArm": (0.01, 0.0, 0.0),
        },
        frame_end: {},
    }

    return _create_keyframed_pose_action(
        armature=armature,
        name=name,
        base_rotations=aim_pose,
        base_location=base_location,
        root_bone=root_bone,
        key_frames=key_frames,
        bone_offsets=bone_offsets,
        cyclic=False,
    )

