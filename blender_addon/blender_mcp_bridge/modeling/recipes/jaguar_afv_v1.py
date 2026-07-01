from __future__ import annotations

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.jaguar_afv_animation import (
    create_jaguar_afv_idle_action,
    create_jaguar_afv_walk_action,
)
from blender_mcp_bridge.modeling.assembly.vehicle_contract import (
    count_asset_tris,
    create_pivot_empty,
    create_root_empty,
    ground_align_root,
)
from blender_mcp_bridge.modeling.design.summit_jaguar_afv import (
    JAGUAR_AFV_ANIMATED_PIVOTS,
    JAGUAR_AFV_BODY_PIVOT,
    JAGUAR_AFV_CANNON_PIVOT,
    JAGUAR_AFV_COAX_PIVOT,
    JAGUAR_AFV_ROOT_NAME,
    JAGUAR_AFV_TURRET_PIVOT,
)
from blender_mcp_bridge.modeling.materials import ensure_summit_materials
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, delete_object_if_exists
from blender_mcp_bridge.modeling.parts.jaguar_afv import (
    AfvCannonSpec,
    AfvCoaxSpec,
    AfvTurretSpec,
    TrackedHullSpec,
    create_afv_cannon,
    create_afv_coax,
    create_afv_turret,
    create_tracked_hull,
)


def _build_jaguar_afv(root: bpy.types.Object) -> list[bpy.types.Object]:
    meshes: list[bpy.types.Object] = []

    body_pivot = create_pivot_empty(JAGUAR_AFV_BODY_PIVOT, Vector((0.0, 0.0, 0.0)), root)
    turret_pivot = create_pivot_empty(
        JAGUAR_AFV_TURRET_PIVOT,
        Vector((0.0, 0.0, 0.88)),
        body_pivot,
    )
    cannon_pivot = create_pivot_empty(
        JAGUAR_AFV_CANNON_PIVOT,
        Vector((0.0, 0.06, 1.42)),
        turret_pivot,
    )
    coax_pivot = create_pivot_empty(
        JAGUAR_AFV_COAX_PIVOT,
        Vector((0.22, 0.04, 0.72)),
        turret_pivot,
    )

    meshes.extend(create_tracked_hull(TrackedHullSpec(), body_pivot).meshes)
    meshes.extend(create_afv_turret(AfvTurretSpec(), turret_pivot).meshes)
    meshes.extend(create_afv_cannon(AfvCannonSpec(), cannon_pivot).meshes)
    meshes.extend(create_afv_coax(AfvCoaxSpec(), coax_pivot).meshes)

    return meshes


def create_summit_jaguar_afv_v1(clear_existing: bool = True) -> dict:
    """Build Human Jaguar AFV — tracked combat vehicle with independent turret."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects("JaguarAFV")

    ensure_summit_materials()
    root = create_root_empty(JAGUAR_AFV_ROOT_NAME)
    meshes = _build_jaguar_afv(root)
    ground_offset = ground_align_root(root)

    idle = create_jaguar_afv_idle_action(JAGUAR_AFV_BODY_PIVOT)
    walk = create_jaguar_afv_walk_action(JAGUAR_AFV_BODY_PIVOT)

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
        "actions": [idle.name, walk.name],
        "animated_pivots": list(JAGUAR_AFV_ANIMATED_PIVOTS),
        "trace_pivots": [JAGUAR_AFV_CANNON_PIVOT, JAGUAR_AFV_COAX_PIVOT],
        "turret_pivot": JAGUAR_AFV_TURRET_PIVOT,
        "message": "Jaguar AFV V1 (tracked hull, turret, cannon + coax trace pivots).",
    }
