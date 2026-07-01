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
from blender_mcp_bridge.modeling.design.summit_gentes_scavenger import (
    SCAVENGER_ANIMATED_PIVOTS,
    SCAVENGER_ROOT_NAME,
)
from blender_mcp_bridge.modeling.materials import (
    M_GENTES_METAL,
    M_GENTES_RUBBER,
    M_GENTES_RUST,
    assign_material,
    ensure_gentes_weathered_materials,
    ensure_prop_materials,
    ensure_summit_materials,
)
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, delete_object_if_exists
from blender_mcp_bridge.modeling.parts.bucket import BucketSpec, create_bucket
from blender_mcp_bridge.modeling.parts.chassis import HeadlightSpec, create_headlight
from blender_mcp_bridge.modeling.parts.hydraulic import HydraulicSpec, create_hydraulic_piston
from blender_mcp_bridge.modeling.parts.scavenger import (
    FrontBumperSpec,
    LoaderArmSpec,
    PickupBedSpec,
    PickupCabSpec,
    PickupChassisSpec,
    RustExhaustSpec,
    create_bucket_weathering,
    create_front_bumper,
    create_loader_arm,
    create_pickup_bed,
    create_pickup_cab,
    create_pickup_chassis,
    create_rust_exhaust,
)
from blender_mcp_bridge.modeling.parts.wheel import WheelSpec, create_wheel


def _build_scavenger(root: bpy.types.Object) -> list[bpy.types.Object]:
    """Assemble Gentes Scavenger: rusty pickup with front loader bucket."""
    meshes: list[bpy.types.Object] = []

    chassis = create_pickup_chassis(PickupChassisSpec(), root)
    meshes.extend(chassis.meshes)

    cab = create_pickup_cab(PickupCabSpec(), root)
    meshes.extend(cab.meshes)

    bed = create_pickup_bed(PickupBedSpec(), root)
    meshes.extend(bed.meshes)

    bumper = create_front_bumper(FrontBumperSpec(), root)
    meshes.extend(bumper.meshes)

    wheel_positions = [
        ("GentesScavenger_Wheel_FL", (-0.62, 0.55)),
        ("GentesScavenger_Wheel_FR", (0.62, 0.55)),
        ("GentesScavenger_Wheel_RL", (-0.62, -0.55)),
        ("GentesScavenger_Wheel_RR", (0.62, -0.55)),
    ]
    for wheel_name, (x, y) in wheel_positions:
        wheel = create_wheel(
            WheelSpec(
                name=wheel_name,
                location=Vector((x, y, 0.0)),
                radius=0.34,
                width=0.28,
                tire_material=M_GENTES_RUBBER,
                hub_material=M_GENTES_RUST,
            ),
            root,
        )
        meshes.extend(wheel.meshes)

    pivot_arm_l = create_pivot_empty(
        "GentesScavenger_Arm_L",
        Vector((-0.55, 0.12, 0.38)),
        root,
    )
    pivot_arm_r = create_pivot_empty(
        "GentesScavenger_Arm_R",
        Vector((0.55, 0.12, 0.38)),
        root,
    )
    pivot_bucket = create_pivot_empty(
        "GentesScavenger_Bucket",
        Vector((0.0, 1.28, 0.22)),
        root,
    )

    arm_l = create_loader_arm(LoaderArmSpec(name="GentesScavenger_Arm_L", x_sign=-1.0), pivot_arm_l)
    arm_r = create_loader_arm(LoaderArmSpec(name="GentesScavenger_Arm_R", x_sign=1.0), pivot_arm_r)
    meshes.extend(arm_l.meshes)
    meshes.extend(arm_r.meshes)

    hyd_l = create_hydraulic_piston(
        HydraulicSpec(name="GentesScavenger_Hydraulic_L", location=Vector((-0.34, 0.28, 0.34))),
        pivot_arm_l,
    )
    hyd_r = create_hydraulic_piston(
        HydraulicSpec(name="GentesScavenger_Hydraulic_R", location=Vector((0.34, 0.28, 0.34))),
        pivot_arm_r,
    )
    for hyd in (hyd_l, hyd_r):
        for mesh in hyd.meshes:
            assign_material(mesh, M_GENTES_METAL)
    meshes.extend(hyd_l.meshes)
    meshes.extend(hyd_r.meshes)

    bucket = create_bucket(
        BucketSpec(
            name="GentesScavenger_Bucket",
            width=1.12,
            depth=0.58,
            height=0.32,
            lip_height=0.22,
            location=Vector((0.0, 0.38, -0.08)),
            material=M_GENTES_METAL,
        ),
        pivot_bucket,
    )
    meshes.extend(bucket.meshes)

    bucket_wear = create_bucket_weathering(pivot_bucket, Vector((0.0, 0.38, -0.08)))
    meshes.extend(bucket_wear.meshes)

    exhaust = create_rust_exhaust(RustExhaustSpec(), root)
    meshes.extend(exhaust.meshes)

    for side, x in (("L", -0.48), ("R", 0.48)):
        headlight = create_headlight(
            HeadlightSpec(
                name=f"GentesScavenger_Headlight_{side}",
                location=Vector((x, 1.12, 0.34)),
            ),
            root,
        )
        meshes.extend(headlight.meshes)

    return meshes


def create_summit_scavenger_v1(clear_existing: bool = True) -> dict:
    """Build Gentes Scavenger V1: pickup harvester with front loader bucket."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects(SCAVENGER_ROOT_NAME)

    ensure_summit_materials()
    ensure_prop_materials()
    ensure_gentes_weathered_materials()

    root = create_root_empty(SCAVENGER_ROOT_NAME)
    meshes = _build_scavenger(root)
    ground_offset = ground_align_root(root)

    idle = create_harvester_idle_action(SCAVENGER_ANIMATED_PIVOTS)
    harvest = create_harvester_harvest_action(SCAVENGER_ANIMATED_PIVOTS)

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(1)

    tri_count = count_asset_tris(root.name)
    return {
        "ok": True,
        "version": 1,
        "root_name": root.name,
        "mesh_count": len(meshes),
        "tri_count": tri_count,
        "ground_offset_m": round(ground_offset, 4),
        "actions": [idle.name, harvest.name],
        "animated_pivots": list(SCAVENGER_ANIMATED_PIVOTS),
        "message": "Gentes Scavenger V1 assembled (weathered pickup + front bucket, idle + harvest).",
    }
