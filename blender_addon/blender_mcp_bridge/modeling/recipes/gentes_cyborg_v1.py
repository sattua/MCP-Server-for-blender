from __future__ import annotations

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.gentes_cyborg_animation import (
    create_cyborg_attack_action,
    create_cyborg_idle_action,
    create_cyborg_walk_action,
)
from blender_mcp_bridge.modeling.assembly.vehicle_contract import (
    count_asset_tris,
    create_pivot_empty,
    create_root_empty,
    ground_align_root,
    mesh_world_min_z,
)
from blender_mcp_bridge.modeling.design.summit_gentes import GENTES_CYBORG_ROOT_NAME
from blender_mcp_bridge.modeling.materials import ensure_summit_materials
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, delete_object_if_exists
from blender_mcp_bridge.modeling.parts.gentes_cyborg import (
    CyborgHeadSpec,
    CyborgLegSpec,
    CyborgTorsoSpec,
    MinigunArmSpec,
    RifleArmSpec,
    create_cyborg_head,
    create_cyborg_heavy_leg,
    create_cyborg_pauldron,
    create_cyborg_torso,
    create_exposed_rifle_arm,
    create_minigun_arm,
)


def _build_gentes_cyborg(root: bpy.types.Object) -> list[bpy.types.Object]:
    """Heavy Gentes cyborg — long legs, articulated arms, minigun + rifle."""
    meshes: list[bpy.types.Object] = []

    body_pivot = create_pivot_empty("GentesCyborg_Body", Vector((0.0, -0.05, 1.14)), root)

    arm_l_pivot = create_pivot_empty("GentesCyborg_Arm_L", Vector((-0.42, 0.02, 0.38)), body_pivot)
    arm_r_pivot = create_pivot_empty("GentesCyborg_Arm_R", Vector((0.42, 0.02, 0.38)), body_pivot)
    gun_pivot = create_pivot_empty("GentesCyborg_Gun", Vector((0.0, 0.08, -0.42)), arm_r_pivot)

    meshes.extend(create_cyborg_torso(CyborgTorsoSpec(), body_pivot).meshes)
    meshes.extend(create_cyborg_head(CyborgHeadSpec(), body_pivot).meshes)
    meshes.extend(create_cyborg_pauldron("L", -1.0, body_pivot))
    meshes.extend(create_cyborg_pauldron("R", 1.0, body_pivot))
    meshes.extend(create_exposed_rifle_arm(RifleArmSpec(), arm_l_pivot).meshes)
    meshes.extend(create_minigun_arm(MinigunArmSpec(), gun_pivot).meshes)

    leg_l = create_pivot_empty("GentesCyborg_Leg_L", Vector((-0.2, -0.02, 1.14)), root)
    leg_r = create_pivot_empty("GentesCyborg_Leg_R", Vector((0.2, -0.02, 1.14)), root)
    meshes.extend(create_cyborg_heavy_leg(CyborgLegSpec(name="GentesCyborg_Leg_L", x_sign=-1.0), leg_l).meshes)
    meshes.extend(create_cyborg_heavy_leg(CyborgLegSpec(name="GentesCyborg_Leg_R", x_sign=1.0), leg_r).meshes)

    return meshes


def create_summit_gentes_cyborg_v1(clear_existing: bool = True) -> dict:
    """Build Gentes Cyborg — long-legged heavy infantry (idle / walk / attack)."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects("GentesCyborg")

    ensure_summit_materials()
    root = create_root_empty(GENTES_CYBORG_ROOT_NAME)
    meshes = _build_gentes_cyborg(root)
    bpy.context.view_layer.update()
    ground_offset = ground_align_root(root)
    bpy.context.view_layer.update()
    float_min = mesh_world_min_z(root)
    if float_min > 0.02:
        root.location.z -= float_min
        ground_offset += float_min
        bpy.context.view_layer.update()

    idle = create_cyborg_idle_action("GentesCyborg_Body")
    walk = create_cyborg_walk_action(
        "GentesCyborg_Leg_L",
        "GentesCyborg_Leg_R",
        "GentesCyborg_Body",
        "GentesCyborg_Arm_L",
        "GentesCyborg_Arm_R",
    )
    attack = create_cyborg_attack_action(
        "GentesCyborg_Gun",
        "GentesCyborg_Body",
        "GentesCyborg_Arm_R",
    )

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(1)

    tri_count = count_asset_tris(root.name)
    return {
        "ok": True,
        "version": 2,
        "root_name": root.name,
        "mesh_count": len(meshes),
        "tri_count": tri_count,
        "ground_offset_m": round(ground_offset, 4),
        "actions": [idle.name, walk.name, attack.name],
        "animated_pivots": [
            "GentesCyborg_Body",
            "GentesCyborg_Leg_L",
            "GentesCyborg_Leg_R",
            "GentesCyborg_Arm_L",
            "GentesCyborg_Arm_R",
            "GentesCyborg_Gun",
        ],
        "message": "Gentes Cyborg V2 (long legs, articulated arms, stomp walk, minigun burst).",
    }
