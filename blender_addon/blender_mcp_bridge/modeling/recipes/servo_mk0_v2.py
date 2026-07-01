from __future__ import annotations

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.infantry_animation import (
    create_infantry_attack_action,
    create_infantry_idle_action,
    create_infantry_walk_action,
)
from blender_mcp_bridge.modeling.assembly.vehicle_contract import (
    count_asset_tris,
    create_pivot_empty,
    create_root_empty,
    ground_align_root,
)
from blender_mcp_bridge.modeling.design.summit_robot import SERVO_MK0_ROOT_NAME
from blender_mcp_bridge.modeling.materials import ensure_summit_materials
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, delete_object_if_exists
from blender_mcp_bridge.modeling.parts.robot import (
    CombatChassisSpec,
    DigitigradeLegSpec,
    EngineCompartmentSpec,
    GunBarrelSpec,
    MotorcycleTorsoSpec,
    TwinShieldsSpec,
    create_combat_chassis,
    create_digitigrade_leg,
    create_engine_compartment,
    create_gun_barrel,
    create_motorcycle_torso,
    create_twin_ballistic_shields,
)


def _build_servo_mk0_v2(root: bpy.types.Object) -> list[bpy.types.Object]:
    """Compact biped walker: twin shields, motorcycle torso, reverse-jointed legs."""
    meshes: list[bpy.types.Object] = []

    body_pivot = create_pivot_empty("ServoMk0_Body", Vector((0.0, -0.06, 0.78)), root)
    gun_pivot = create_pivot_empty("ServoMk0_Gun", Vector((0.0, 0.38, 0.8)), body_pivot)

    meshes.extend(create_combat_chassis(CombatChassisSpec(), body_pivot).meshes)
    meshes.extend(create_motorcycle_torso(MotorcycleTorsoSpec(), body_pivot).meshes)
    meshes.extend(create_engine_compartment(EngineCompartmentSpec(), body_pivot).meshes)
    meshes.extend(create_twin_ballistic_shields(TwinShieldsSpec(), body_pivot).meshes)
    meshes.extend(create_gun_barrel(GunBarrelSpec(), gun_pivot).meshes)

    leg_l_pivot = create_pivot_empty("ServoMk0_Leg_L", Vector((-0.22, -0.04, 0.76)), root)
    leg_r_pivot = create_pivot_empty("ServoMk0_Leg_R", Vector((0.22, -0.04, 0.76)), root)

    meshes.extend(create_digitigrade_leg(DigitigradeLegSpec(name="ServoMk0_Leg_L", x_sign=-1.0), leg_l_pivot).meshes)
    meshes.extend(create_digitigrade_leg(DigitigradeLegSpec(name="ServoMk0_Leg_R", x_sign=1.0), leg_r_pivot).meshes)

    return meshes


def create_summit_servo_mk0_v2(clear_existing: bool = True) -> dict:
    """Build Servo Mk0 — compact C&C-style combat walker (idle / walk / attack)."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects("ServoMk0")

    ensure_summit_materials()
    root = create_root_empty(SERVO_MK0_ROOT_NAME)
    meshes = _build_servo_mk0_v2(root)
    root.scale = Vector((0.68, 0.68, 0.68))
    bpy.context.view_layer.update()
    ground_offset = ground_align_root(root)

    idle = create_infantry_idle_action("ServoMk0_Body")
    walk = create_infantry_walk_action("ServoMk0_Leg_L", "ServoMk0_Leg_R", "ServoMk0_Body")
    attack = create_infantry_attack_action("ServoMk0_Gun", "ServoMk0_Body")

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(1)

    tri_count = count_asset_tris(root.name)
    return {
        "ok": True,
        "version": 3,
        "root_name": root.name,
        "mesh_count": len(meshes),
        "tri_count": tri_count,
        "ground_offset_m": round(ground_offset, 4),
        "actions": [idle.name, walk.name, attack.name],
        "animated_pivots": [
            "ServoMk0_Body",
            "ServoMk0_Leg_L",
            "ServoMk0_Leg_R",
            "ServoMk0_Gun",
        ],
        "message": "Servo Mk0 V3 styled (twin shields, motorcycle torso, hydraulics).",
    }
