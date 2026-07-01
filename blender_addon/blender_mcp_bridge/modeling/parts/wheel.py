from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box, create_cylinder
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class WheelSpec:
    name: str
    location: Vector
    radius: float = 0.42
    width: float = 0.38
    segments: int = 8
    tire_material: str = M_BODY
    hub_material: str = M_BODY


def create_wheel(spec: WheelSpec, parent: bpy.types.Object) -> PartResult:
    tire = create_cylinder(
        spec.name,
        spec.radius,
        spec.width,
        spec.location + Vector((0.0, 0.0, spec.radius)),
        segments=spec.segments,
        axis="X",
    )
    assign_material(tire, spec.tire_material)
    parent_keep_transform(tire, parent)

    hub = create_cylinder(
        f"{spec.name}_Hub",
        spec.radius * 0.42,
        spec.width * 1.05,
        spec.location + Vector((0.0, 0.0, spec.radius)),
        segments=max(6, spec.segments // 2),
        axis="X",
    )
    assign_material(hub, spec.hub_material)
    parent_keep_transform(hub, parent)

    return PartResult(root=tire, meshes=[tire, hub])
