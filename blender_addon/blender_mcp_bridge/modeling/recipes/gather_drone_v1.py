from __future__ import annotations

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.gather_drone_animation import (
    create_gather_drone_harvest_action,
    create_gather_drone_idle_action,
)
from blender_mcp_bridge.modeling.assembly.vehicle_contract import (
    count_asset_tris,
    create_pivot_empty,
    create_root_empty,
    ground_align_root,
    mesh_world_min_z,
)
from blender_mcp_bridge.modeling.design.summit_gather_drone import (
    GATHER_DRONE_ANIMATED_PIVOTS,
    GATHER_DRONE_ROOT_NAME,
)
from blender_mcp_bridge.modeling.materials import ensure_summit_materials
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, delete_object_if_exists
from blender_mcp_bridge.modeling.parts.gather_drone import (
    CargoBaySpec,
    PropellerSpec,
    SquareChassisSpec,
    SuctionIntakeSpec,
    create_cargo_bay,
    create_corner_propeller,
    create_square_chassis,
    create_suction_intake,
)

_PROP_CORNERS = (
    ("GatherDrone_Prop_FL", (-0.36, 0.36)),
    ("GatherDrone_Prop_FR", (0.36, 0.36)),
    ("GatherDrone_Prop_RL", (-0.36, -0.36)),
    ("GatherDrone_Prop_RR", (0.36, -0.36)),
)


def _build_gather_drone(root: bpy.types.Object) -> list[bpy.types.Object]:
    meshes: list[bpy.types.Object] = []

    body_pivot = create_pivot_empty("GatherDrone_Body", Vector((0.0, 0.0, 0.0)), root)
    suction_pivot = create_pivot_empty("GatherDrone_Suction", Vector((0.0, 0.0, 0.28)), body_pivot)

    meshes.extend(create_square_chassis(SquareChassisSpec(), body_pivot).meshes)
    meshes.extend(create_cargo_bay(CargoBaySpec(), body_pivot).meshes)
    meshes.extend(create_suction_intake(SuctionIntakeSpec(), suction_pivot).meshes)

    for prop_name, (x, y) in _PROP_CORNERS:
        prop_pivot = create_pivot_empty(prop_name, Vector((x, y, 0.3)), body_pivot)
        meshes.extend(
            create_corner_propeller(
                PropellerSpec(name=prop_name, location=Vector((0.0, 0.0, 0.0))),
                prop_pivot,
            ).meshes
        )

    return meshes


def create_summit_gather_drone_v1(clear_existing: bool = True) -> dict:
    """Build Robot Gather Drone — square hover harvester with suction intake."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects("GatherDrone")

    ensure_summit_materials()
    root = create_root_empty(GATHER_DRONE_ROOT_NAME)
    meshes = _build_gather_drone(root)
    bpy.context.view_layer.update()
    ground_offset = ground_align_root(root)
    bpy.context.view_layer.update()
    float_min = mesh_world_min_z(root)
    if float_min > 0.02:
        root.location.z -= float_min
        ground_offset += float_min
        bpy.context.view_layer.update()

    prop_names = tuple(name for name, _ in _PROP_CORNERS)
    idle = create_gather_drone_idle_action("GatherDrone_Body", prop_names)
    harvest = create_gather_drone_harvest_action("GatherDrone_Body", "GatherDrone_Suction", prop_names)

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
        "animated_pivots": list(GATHER_DRONE_ANIMATED_PIVOTS),
        "message": "Gather Drone V1 (square chassis, corner props, suction harvest).",
    }
