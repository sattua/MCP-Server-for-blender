from __future__ import annotations

import bpy

from blender_mcp_bridge.modeling.assembly.building_animation import create_building_idle_action
from blender_mcp_bridge.modeling.assembly.vehicle_contract import (
    count_asset_tris,
    create_root_empty,
    ground_align_root,
)
from blender_mcp_bridge.modeling.design.summit_human_building import (
    OPERATIONS_CENTER_ANIMATED_PIVOTS,
    OPERATIONS_CENTER_ROOT_NAME,
)
from blender_mcp_bridge.modeling.materials import ensure_summit_materials
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, delete_object_if_exists
from blender_mcp_bridge.modeling.parts.operations_center import create_operations_center


def create_summit_operations_center_v1(clear_existing: bool = True) -> dict:
    """Build Human Operations Center V1 — NORAD-style office HQ with roof whirlybirds."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects(OPERATIONS_CENTER_ROOT_NAME)

    ensure_summit_materials()
    root = create_root_empty(OPERATIONS_CENTER_ROOT_NAME)
    meshes = create_operations_center(root)
    ground_offset = ground_align_root(root)

    idle = create_building_idle_action(OPERATIONS_CENTER_ANIMATED_PIVOTS)

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 24
    bpy.context.scene.frame_set(1)

    tri_count = count_asset_tris(root.name)
    return {
        "ok": True,
        "version": 1,
        "root_name": root.name,
        "mesh_count": len(meshes),
        "tri_count": tri_count,
        "ground_offset_m": round(ground_offset, 4),
        "actions": [idle.name],
        "animated_pivots": list(OPERATIONS_CENTER_ANIMATED_PIVOTS),
        "message": "Human Operations Center V1 (NORAD-style HQ, whirlybird idle).",
    }
