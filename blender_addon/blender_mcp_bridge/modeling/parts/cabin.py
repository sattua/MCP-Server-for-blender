from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, M_GLASS_DARK, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class CabinSpec:
    name: str = "Bobcat_Cab"
    width: float = 1.75
    depth: float = 1.15
    base_height: float = 0.72
    roof_rise: float = 0.38
    location: Vector = Vector((0.0, -1.05, 0.0))


def create_cabin(spec: CabinSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    base = create_box(
        f"{spec.name}_Base",
        Vector((spec.width, spec.depth, spec.base_height)),
        spec.location + Vector((0.0, 0.0, spec.base_height * 0.5)),
    )
    assign_material(base, M_BODY)
    parent_keep_transform(base, parent)
    meshes.append(base)

    roof = create_box(
        f"{spec.name}_Roof",
        Vector((spec.width * 0.96, spec.depth * 0.88, 0.22)),
        spec.location + Vector((0.0, -0.04, spec.base_height + spec.roof_rise * 0.45)),
    )
    roof.rotation_euler = Euler((-0.32, 0.0, 0.0), "XYZ")
    assign_material(roof, M_BODY)
    parent_keep_transform(roof, parent)
    meshes.append(roof)

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        window = create_box(
            f"{spec.name}_Window_{side}",
            Vector((0.08, spec.depth * 0.55, spec.base_height * 0.42)),
            spec.location
            + Vector((x_sign * spec.width * 0.48, 0.02, spec.base_height * 0.52)),
        )
        assign_material(window, M_GLASS_DARK)
        parent_keep_transform(window, parent)
        meshes.append(window)

    return PartResult(root=base, meshes=meshes)
