from __future__ import annotations

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, M_GLASS_DARK, M_TEAM_TRIM, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box
from blender_mcp_bridge.modeling.parts.whirlybird import WhirlybirdSpec, create_whirlybird
from blender_mcp_bridge.modeling.types import PartResult


def _window_band(name: str, location: Vector, parent: bpy.types.Object) -> bpy.types.Object:
    band = create_box(name, Vector((2.4, 0.08, 0.22)), location)
    assign_material(band, M_GLASS_DARK)
    parent_keep_transform(band, parent)
    return band


def create_operations_center(root: bpy.types.Object) -> list[bpy.types.Object]:
    """NORAD-inspired low office HQ: H-plan, flat roof, central lobby, roof whirlybirds."""
    meshes: list[bpy.types.Object] = []
    footprint = 3.0

    slab = create_box(
        "HumanOperationsCenter_Slab",
        Vector((footprint, footprint, 0.12)),
        Vector((0.0, 0.0, 0.06)),
    )
    assign_material(slab, M_BODY)
    parent_keep_transform(slab, root)
    meshes.append(slab)

    wing_h = 1.02
    wing_z = 0.12 + wing_h * 0.5
    for side, y_sign, suffix in (("N", -1.0, "North"), ("S", 1.0, "South")):
        wing = create_box(
            f"HumanOperationsCenter_Wing_{suffix}",
            Vector((2.65, 0.92, wing_h)),
            Vector((0.0, y_sign * 0.78, wing_z)),
        )
        assign_material(wing, M_BODY)
        parent_keep_transform(wing, root)
        meshes.append(wing)

        for band_index, z_offset in enumerate((0.18, -0.12)):
            band = _window_band(
                f"HumanOperationsCenter_Windows_{suffix}_{band_index}",
                Vector((0.0, y_sign * 0.78, wing_z + z_offset)),
                root,
            )
            meshes.append(band)

        parapet = create_box(
            f"HumanOperationsCenter_Parapet_{suffix}",
            Vector((2.7, 0.96, 0.08)),
            Vector((0.0, y_sign * 0.78, wing_z + wing_h * 0.5 + 0.04)),
        )
        assign_material(parapet, M_BODY)
        parent_keep_transform(parapet, root)
        meshes.append(parapet)

    lobby_h = 1.28
    lobby_z = 0.12 + lobby_h * 0.5
    lobby = create_box(
        "HumanOperationsCenter_Lobby",
        Vector((1.15, 2.35, lobby_h)),
        Vector((0.0, 0.0, lobby_z)),
    )
    assign_material(lobby, M_BODY)
    parent_keep_transform(lobby, root)
    meshes.append(lobby)

    trim = create_box(
        "HumanOperationsCenter_TeamTrim",
        Vector((1.08, 2.28, 0.12)),
        Vector((0.0, 0.0, lobby_z + 0.08)),
    )
    assign_material(trim, M_TEAM_TRIM)
    parent_keep_transform(trim, root)
    meshes.append(trim)

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        glass = create_box(
            f"HumanOperationsCenter_LobbyGlass_{side}",
            Vector((0.06, 0.55, 0.42)),
            Vector((x_sign * 0.52, 0.35, lobby_z + 0.05)),
        )
        assign_material(glass, M_GLASS_DARK)
        parent_keep_transform(glass, root)
        meshes.append(glass)

    door = create_box(
        "HumanOperationsCenter_Door",
        Vector((0.72, 0.08, 0.95)),
        Vector((0.0, 1.22, 0.12 + 0.95 * 0.5)),
    )
    assign_material(door, M_GLASS_DARK)
    parent_keep_transform(door, root)
    meshes.append(door)

    canopy = create_box(
        "HumanOperationsCenter_Canopy",
        Vector((1.05, 0.42, 0.1)),
        Vector((0.0, 1.38, lobby_z + lobby_h * 0.5 + 0.02)),
    )
    assign_material(canopy, M_BODY)
    parent_keep_transform(canopy, root)
    meshes.append(canopy)

    canopy_post_l = create_box(
        "HumanOperationsCenter_CanopyPost_L",
        Vector((0.08, 0.08, 0.55)),
        Vector((-0.42, 1.22, lobby_z + 0.18)),
    )
    assign_material(canopy_post_l, M_BODY)
    parent_keep_transform(canopy_post_l, root)
    meshes.append(canopy_post_l)

    canopy_post_r = create_box(
        "HumanOperationsCenter_CanopyPost_R",
        Vector((0.08, 0.08, 0.55)),
        Vector((0.42, 1.22, lobby_z + 0.18)),
    )
    assign_material(canopy_post_r, M_BODY)
    parent_keep_transform(canopy_post_r, root)
    meshes.append(canopy_post_r)

    roof_z = lobby_z + lobby_h * 0.5 + 0.06
    for side, x in (("L", -0.62), ("R", 0.62)):
        whirly = create_whirlybird(
            WhirlybirdSpec(name=f"HumanOperationsCenter_Whirly_{side}", location=Vector((x, -0.15, roof_z))),
            root,
        )
        meshes.extend(whirly.meshes)

    return meshes
