from __future__ import annotations

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.action_utils import iter_action_fcurves
from blender_mcp_bridge.modeling.materials import M_BODY, M_TEAM_TRIM, assign_material, ensure_summit_materials
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, count_scene_tris, create_box, delete_object_if_exists


def _ensure_action(name: str) -> bpy.types.Action:
    action = bpy.data.actions.get(name)
    if action is None:
        action = bpy.data.actions.new(name=name)
    return action


def _parent_keep_transform(child: bpy.types.Object, parent: bpy.types.Object) -> None:
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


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


def _build_meshes(root: bpy.types.Object) -> list[bpy.types.Object]:
    """Low-poly Bobcat blockout: chassis, cabin, arms, bucket, wheels."""
    meshes: list[bpy.types.Object] = []

    chassis = create_box(
        "Bobcat_Chassis",
        Vector((2.0, 3.2, 0.45)),
        Vector((0.0, -0.2, 0.225)),
    )
    assign_material(chassis, M_BODY)
    _parent_keep_transform(chassis, root)
    meshes.append(chassis)

    cabin = create_box(
        "Bobcat_Cabin",
        Vector((1.6, 1.2, 0.85)),
        Vector((0.0, -1.0, 0.875)),
    )
    assign_material(cabin, M_BODY)
    _parent_keep_transform(cabin, root)
    meshes.append(cabin)

    trim = create_box(
        "Bobcat_TeamTrim",
        Vector((2.05, 3.25, 0.08)),
        Vector((0.0, -0.2, 0.49)),
    )
    assign_material(trim, M_TEAM_TRIM)
    _parent_keep_transform(trim, root)
    meshes.append(trim)

    arm_l = create_box(
        "Bobcat_Arm_L",
        Vector((0.18, 1.1, 0.22)),
        Vector((-0.55, 0.35, 0.55)),
    )
    assign_material(arm_l, M_BODY)
    _parent_keep_transform(arm_l, root)
    meshes.append(arm_l)

    arm_r = create_box(
        "Bobcat_Arm_R",
        Vector((0.18, 1.1, 0.22)),
        Vector((0.55, 0.35, 0.55)),
    )
    assign_material(arm_r, M_BODY)
    _parent_keep_transform(arm_r, root)
    meshes.append(arm_r)

    bucket = create_box(
        "Bobcat_Bucket",
        Vector((1.7, 0.65, 0.35)),
        Vector((0.0, 1.85, 0.22)),
    )
    assign_material(bucket, M_BODY)
    _parent_keep_transform(bucket, root)
    meshes.append(bucket)

    wheel_specs = [
        ("Bobcat_Wheel_FL", (-0.95, 1.0)),
        ("Bobcat_Wheel_FR", (0.95, 1.0)),
        ("Bobcat_Wheel_RL", (-0.95, -1.0)),
        ("Bobcat_Wheel_RR", (0.95, -1.0)),
    ]
    for wheel_name, (x, y) in wheel_specs:
        wheel = create_box(
            wheel_name,
            Vector((0.35, 0.35, 0.35)),
            Vector((x, y, 0.175)),
        )
        assign_material(wheel, M_BODY)
        _parent_keep_transform(wheel, root)
        meshes.append(wheel)

    return meshes


def _mesh_world_min_z(root: bpy.types.Object) -> float:
    min_z = 0.0
    found = False
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        parent = obj
        while parent is not None:
            if parent.name == root.name:
                corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
                z = min(corner.z for corner in corners)
                min_z = z if not found else min(min_z, z)
                found = True
                break
            parent = parent.parent
    return min_z if found else 0.0


def _ground_align_root(root: bpy.types.Object) -> float:
    bpy.context.view_layer.update()
    min_z = _mesh_world_min_z(root)
    if min_z >= -1e-4:
        return 0.0
    root.location.z -= min_z
    bpy.context.view_layer.update()
    return -min_z


def _create_idle_action(root: bpy.types.Object) -> bpy.types.Action:
    action = _ensure_action("idle")
    rest = (0.0, 0.0, 0.0)
    for name in ("Bobcat_Arm_L", "Bobcat_Arm_R", "Bobcat_Bucket"):
        obj = bpy.data.objects.get(name)
        if obj is not None:
            _set_object_rotation_keyframes(obj, [1], [rest], action)
    action.use_fake_user = True
    return action


def _create_harvest_action(root: bpy.types.Object) -> bpy.types.Action:
    action = _ensure_action("harvest")
    rest = (0.0, 0.0, 0.0)
    raised = (-0.35, 0.0, 0.0)
    scoop = (-0.55, 0.15, 0.0)
    bucket_down = (0.45, 0.0, 0.0)
    bucket_scoop = (0.75, 0.0, 0.0)
    frames = [1, 12, 24, 36, 48]

    arm_l = bpy.data.objects["Bobcat_Arm_L"]
    arm_r = bpy.data.objects["Bobcat_Arm_R"]
    bucket = bpy.data.objects["Bobcat_Bucket"]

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


def create_summit_bobcat(clear_existing: bool = True) -> dict:
    """Build a low-poly Bobcat harvester blockout with idle + harvest actions."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects("Bobcat")

    ensure_summit_materials()

    root = bpy.data.objects.new("Bobcat", None)
    bpy.context.scene.collection.objects.link(root)
    root.empty_display_type = "PLAIN_AXES"
    root.location = Vector((0.0, 0.0, 0.0))

    meshes = _build_meshes(root)
    ground_offset = _ground_align_root(root)

    idle = _create_idle_action(root)
    harvest = _create_harvest_action(root)

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(1)

    return {
        "ok": True,
        "root_name": root.name,
        "mesh_count": len(meshes),
        "tri_count": count_scene_tris(),
        "ground_offset_m": round(ground_offset, 4),
        "actions": [idle.name, harvest.name],
        "message": "Bobcat blockout created with idle + harvest animations.",
    }
