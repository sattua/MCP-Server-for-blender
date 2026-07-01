from __future__ import annotations

from mathutils import Vector

import bpy

from blender_mcp_bridge.modeling.assembly.vehicle_animation import (
    create_harvester_harvest_action,
    create_harvester_idle_action,
)
from blender_mcp_bridge.modeling.assembly.vehicle_contract import (
    count_asset_tris,
    create_pivot_empty,
    create_root_empty,
    ground_align_root,
)
from blender_mcp_bridge.modeling.design.summit_vehicle import BOBCAT_ANIMATED_PIVOTS
from blender_mcp_bridge.modeling.materials import ensure_summit_materials
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, delete_object_if_exists
from blender_mcp_bridge.modeling.parts.arm import ArmSpec, create_arm_boom
from blender_mcp_bridge.modeling.parts.bucket import BucketSpec, create_bucket
from blender_mcp_bridge.modeling.parts.cabin import CabinSpec, create_cabin
from blender_mcp_bridge.modeling.parts.chassis import (
    ChassisSpec,
    ExhaustSpec,
    FenderSpec,
    GrilleSpec,
    HeadlightSpec,
    create_chassis,
    create_exhaust,
    create_fender,
    create_grille,
    create_headlight,
)
from blender_mcp_bridge.modeling.parts.hydraulic import HydraulicSpec, create_hydraulic_piston
from blender_mcp_bridge.modeling.parts.wheel import WheelSpec, create_wheel


def _build_bobcat_v2(root: bpy.types.Object) -> list[bpy.types.Object]:
    """Assemble Bobcat V2 from reusable RTS parts (silhouette-first)."""
    meshes: list[bpy.types.Object] = []

    chassis = create_chassis(ChassisSpec(), root)
    meshes.extend(chassis.meshes)

    cab = create_cabin(CabinSpec(), root)
    meshes.extend(cab.meshes)

    wheel_positions = [
        ("Bobcat_Wheel_FL", (-1.02, 0.95)),
        ("Bobcat_Wheel_FR", (1.02, 0.95)),
        ("Bobcat_Wheel_RL", (-1.02, -0.85)),
        ("Bobcat_Wheel_RR", (1.02, -0.85)),
    ]
    for wheel_name, (x, y) in wheel_positions:
        wheel = create_wheel(WheelSpec(name=wheel_name, location=Vector((x, y, 0.0))), root)
        meshes.extend(wheel.meshes)
        create_fender(
            FenderSpec(
                name=f"{wheel_name}_Fender",
                location=Vector((x * 1.08, y, 0.42)),
                size=Vector((0.32, 0.82, 0.38)),
            ),
            root,
        )

    pivot_arm_l = create_pivot_empty("Bobcat_Arm_L", Vector((-0.68, 0.15, 0.52)), root)
    pivot_arm_r = create_pivot_empty("Bobcat_Arm_R", Vector((0.68, 0.15, 0.52)), root)
    pivot_bucket = create_pivot_empty("Bobcat_Bucket", Vector((0.0, 1.55, 0.28)), root)

    arm_l = create_arm_boom(
        ArmSpec(name="Bobcat_Arm_L", x_sign=-1.0, pivot_location=pivot_arm_l.location),
        pivot_arm_l,
    )
    arm_r = create_arm_boom(
        ArmSpec(name="Bobcat_Arm_R", x_sign=1.0, pivot_location=pivot_arm_r.location),
        pivot_arm_r,
    )
    meshes.extend(arm_l.meshes)
    meshes.extend(arm_r.meshes)

    hyd_l = create_hydraulic_piston(
        HydraulicSpec(name="Bobcat_Hydraulic_L", location=Vector((-0.42, 0.35, 0.48))),
        pivot_arm_l,
    )
    hyd_r = create_hydraulic_piston(
        HydraulicSpec(name="Bobcat_Hydraulic_R", location=Vector((0.42, 0.35, 0.48))),
        pivot_arm_r,
    )
    meshes.extend(hyd_l.meshes)
    meshes.extend(hyd_r.meshes)

    bucket = create_bucket(
        BucketSpec(location=Vector((0.0, 0.42, -0.12))),
        pivot_bucket,
    )
    meshes.extend(bucket.meshes)

    exhaust = create_exhaust(ExhaustSpec(), root)
    meshes.extend(exhaust.meshes)

    grille = create_grille(GrilleSpec(), root)
    meshes.extend(grille.meshes)

    for side, x in (("L", -0.72), ("R", 0.72)):
        headlight = create_headlight(
            HeadlightSpec(name=f"Bobcat_Headlight_{side}", location=Vector((x, -1.55, 0.48))),
            root,
        )
        meshes.extend(headlight.meshes)

    return meshes


def create_summit_bobcat_v2(clear_existing: bool = True) -> dict:
    """Build Bobcat V2: chunky RTS harvester from reusable mechanical parts."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects("Bobcat")

    ensure_summit_materials()
    root = create_root_empty("Bobcat")
    meshes = _build_bobcat_v2(root)
    ground_offset = ground_align_root(root)

    idle = create_harvester_idle_action(BOBCAT_ANIMATED_PIVOTS)
    harvest = create_harvester_harvest_action(BOBCAT_ANIMATED_PIVOTS)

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
        "actions": [idle.name, harvest.name],
        "animated_pivots": list(BOBCAT_ANIMATED_PIVOTS),
        "message": "Bobcat V2 assembled with RTS parts catalog (idle + harvest preserved).",
    }
