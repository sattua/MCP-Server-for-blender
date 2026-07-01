from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import create_pivot_empty, parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box, create_cylinder
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class WhirlybirdSpec:
    name: str
    location: Vector


def create_whirlybird(spec: WhirlybirdSpec, parent: bpy.types.Object) -> PartResult:
    """Roof turbine ventilator (whirlybird) with spinning rotor pivot."""
    meshes: list[bpy.types.Object] = []

    pivot = create_pivot_empty(spec.name, spec.location, parent)

    base = create_cylinder(
        f"{spec.name}_Base",
        0.14,
        0.08,
        Vector((0.0, 0.0, 0.0)),
        segments=8,
        axis="Z",
    )
    assign_material(base, M_BODY)
    parent_keep_transform(base, pivot)
    meshes.append(base)

    cowl = create_cylinder(
        f"{spec.name}_Cowl",
        0.18,
        0.06,
        Vector((0.0, 0.0, 0.05)),
        segments=8,
        axis="Z",
    )
    assign_material(cowl, M_BODY)
    parent_keep_transform(cowl, pivot)
    meshes.append(cowl)

    rotor_pivot = create_pivot_empty(f"{spec.name}_Rotor", Vector((0.0, 0.0, 0.1)), pivot)

    for index in range(6):
        angle = index * (3.14159265 * 2.0 / 6.0)
        vane = create_box(
            f"{spec.name}_Vane_{index}",
            Vector((0.06, 0.22, 0.02)),
            Vector((0.0, 0.0, 0.0)),
        )
        vane.rotation_euler = Euler((0.0, 0.0, angle), "XYZ")
        assign_material(vane, M_BODY)
        parent_keep_transform(vane, rotor_pivot)
        meshes.append(vane)

    hub = create_cylinder(
        f"{spec.name}_Hub",
        0.04,
        0.03,
        Vector((0.0, 0.0, 0.0)),
        segments=6,
        axis="Z",
    )
    assign_material(hub, M_BODY)
    parent_keep_transform(hub, rotor_pivot)
    meshes.append(hub)

    return PartResult(root=pivot, meshes=meshes)
