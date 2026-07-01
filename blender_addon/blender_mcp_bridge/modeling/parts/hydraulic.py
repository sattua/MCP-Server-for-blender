from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_cylinder
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class HydraulicSpec:
    name: str
    location: Vector
    length: float = 0.95
    barrel_radius: float = 0.07
    rod_radius: float = 0.045
    tilt_x: float = -0.55


def create_hydraulic_piston(spec: HydraulicSpec, parent: bpy.types.Object) -> PartResult:
    barrel = create_cylinder(
        f"{spec.name}_Barrel",
        spec.barrel_radius,
        spec.length * 0.62,
        spec.location + Vector((0.0, 0.0, spec.length * 0.22)),
        segments=6,
        axis="Z",
    )
    barrel.rotation_euler = Euler((spec.tilt_x, 0.0, 0.0), "XYZ")
    assign_material(barrel, M_BODY)
    parent_keep_transform(barrel, parent)

    rod = create_cylinder(
        f"{spec.name}_Rod",
        spec.rod_radius,
        spec.length * 0.48,
        spec.location + Vector((0.0, 0.0, spec.length * 0.58)),
        segments=6,
        axis="Z",
    )
    rod.rotation_euler = Euler((spec.tilt_x * 0.85, 0.0, 0.0), "XYZ")
    assign_material(rod, M_BODY)
    parent_keep_transform(rod, parent)

    return PartResult(root=barrel, meshes=[barrel, rod])
