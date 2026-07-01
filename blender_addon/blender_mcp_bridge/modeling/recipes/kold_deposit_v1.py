from __future__ import annotations

import bpy

from blender_mcp_bridge.modeling.assembly.vehicle_contract import (
    count_asset_tris,
    create_root_empty,
    ground_align_root,
)
from blender_mcp_bridge.modeling.design.summit_prop import KOLD_DEPOSIT_ROOT_NAME
from blender_mcp_bridge.modeling.materials import ensure_prop_materials
from blender_mcp_bridge.modeling.mesh_utils import clear_model_objects, delete_object_if_exists
from blender_mcp_bridge.modeling.parts.kold import KoldDepositClusterSpec, create_kold_deposit_cluster


def create_summit_kold_deposit_v1(clear_existing: bool = True) -> dict:
    """Build a low-profile Kold deposit: scattered gold motes on the ground."""
    delete_object_if_exists("Cube")

    if clear_existing:
        clear_model_objects(KOLD_DEPOSIT_ROOT_NAME)

    ensure_prop_materials()
    root = create_root_empty(KOLD_DEPOSIT_ROOT_NAME)
    meshes = create_kold_deposit_cluster(KoldDepositClusterSpec(), root).meshes
    bpy.context.view_layer.update()
    ground_offset = ground_align_root(root)

    tri_count = count_asset_tris(root.name)
    return {
        "ok": True,
        "version": 1,
        "root_name": root.name,
        "mesh_count": len(meshes),
        "mote_count": len(meshes),
        "tri_count": tri_count,
        "ground_offset_m": round(ground_offset, 4),
        "message": "Kold deposit V1 — low gold motes scattered on ground.",
    }
