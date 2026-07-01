from __future__ import annotations

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import (
    count_asset_tris,
    create_pivot_empty,
    create_root_empty,
    ground_align_root,
    mesh_world_min_z,
)
from blender_mcp_bridge.modeling.assembly.zenox_ze_animation import (
    create_ze_harvest_action,
    create_ze_idle_action,
    create_ze_walk_action,
)
from blender_mcp_bridge.modeling.design.summit_zenox_ze import (
    ZE_ANIMATED_PIVOTS,
    ZE_ROOT_NAME,
)
from blender_mcp_bridge.modeling.materials import ensure_summit_materials, ensure_zenox_materials
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, delete_object_if_exists
from blender_mcp_bridge.modeling.parts.zenox_ze import (
    ZeBodySpec,
    ZeHeadSpec,
    create_ze_body_mid,
    create_ze_flagella,
    create_ze_head,
)


def _build_zenox_ze(root: bpy.types.Object) -> tuple[list[bpy.types.Object], tuple[str, ...]]:
    meshes: list[bpy.types.Object] = []

    body_pivot = create_pivot_empty("ZenoxZe_Body", Vector((0.0, 0.0, 0.38)), root)
    harvest_pivot = create_pivot_empty("ZenoxZe_Harvest", Vector((0.0, 0.52, 0.54)), body_pivot)

    head = create_ze_head(ZeHeadSpec(), harvest_pivot)
    meshes.extend(head.meshes)

    mid = create_ze_body_mid(ZeBodySpec(), body_pivot)
    meshes.extend(mid.meshes)

    tail_meshes, tail_names = create_ze_flagella(body_pivot)
    meshes.extend(tail_meshes)

    return meshes, tuple(tail_names)


def create_summit_zenox_ze_v1(clear_existing: bool = True) -> dict:
    """Build Zenox Ze V1 — sperm-like harvester with many tails and mask eyes."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects(ZE_ROOT_NAME)

    ensure_summit_materials()
    ensure_zenox_materials()

    root = create_root_empty(ZE_ROOT_NAME)
    meshes, tail_names = _build_zenox_ze(root)
    bpy.context.view_layer.update()
    ground_offset = ground_align_root(root)
    for _ in range(4):
        bpy.context.view_layer.update()
        float_min = mesh_world_min_z(root)
        if float_min >= -0.01:
            break
        root.location.z -= float_min
        ground_offset -= float_min
    bpy.context.view_layer.update()

    idle = create_ze_idle_action("ZenoxZe_Body", tail_names)
    walk = create_ze_walk_action("ZenoxZe_Body", tail_names)
    harvest = create_ze_harvest_action("ZenoxZe_Body", "ZenoxZe_Harvest", tail_names)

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
        "actions": [idle.name, walk.name, harvest.name],
        "animated_pivots": list(ZE_ANIMATED_PIVOTS),
        "message": "Zenox Ze V1 (sperm harvester, 8 tails, idle/walk/harvest).",
    }
