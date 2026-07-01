from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class ArmSpec:
    name: str
    x_sign: float
    pivot_location: Vector


def create_arm_boom(spec: ArmSpec, pivot: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    upper = create_box(
        f"{spec.name}_Upper",
        Vector((0.22, 1.15, 0.28)),
        Vector((spec.x_sign * 0.08, 0.42, 0.08)),
    )
    assign_material(upper, M_BODY)
    parent_keep_transform(upper, pivot)
    meshes.append(upper)

    fore = create_box(
        f"{spec.name}_Fore",
        Vector((0.2, 0.95, 0.22)),
        Vector((spec.x_sign * 0.1, 1.02, -0.08)),
    )
    fore.rotation_euler[0] = -0.42
    assign_material(fore, M_BODY)
    parent_keep_transform(fore, pivot)
    meshes.append(fore)

    joint = create_box(
        f"{spec.name}_Joint",
        Vector((0.26, 0.26, 0.26)),
        Vector((spec.x_sign * 0.06, 0.08, 0.02)),
    )
    assign_material(joint, M_BODY)
    parent_keep_transform(joint, pivot)
    meshes.append(joint)

    return PartResult(root=pivot, meshes=meshes)
