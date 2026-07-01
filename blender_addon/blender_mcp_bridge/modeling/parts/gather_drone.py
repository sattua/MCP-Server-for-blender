from __future__ import annotations

import math
from dataclasses import dataclass

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, M_LIGHT, M_TEAM_LED, M_TEAM_TRIM, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box, create_cylinder
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class SquareChassisSpec:
    name: str = "GatherDrone_Chassis"
    size: float = 0.72
    height: float = 0.22
    location: Vector = Vector((0.0, 0.0, 0.42))


def create_square_chassis(spec: SquareChassisSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    body = create_box(
        spec.name,
        Vector((spec.size, spec.size, spec.height)),
        spec.location,
    )
    assign_material(body, M_BODY)
    parent_keep_transform(body, parent)
    meshes.append(body)

    bevel_h = spec.height * 0.55
    for index, (x_sign, y_sign) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        lip = create_box(
            f"{spec.name}_Bevel_{index}",
            Vector((spec.size * 0.22, spec.size * 0.22, bevel_h)),
            spec.location
            + Vector((x_sign * spec.size * 0.38, y_sign * spec.size * 0.38, -spec.height * 0.18)),
        )
        lip.rotation_euler = Euler((0.12 * y_sign, 0.12 * x_sign, 0.0), "XYZ")
        assign_material(lip, M_BODY)
        parent_keep_transform(lip, parent)
        meshes.append(lip)

    strap = create_box(
        f"{spec.name}_TeamStrap",
        Vector((spec.size * 0.88, 0.05, 0.05)),
        spec.location + Vector((0.0, 0.0, spec.height * 0.42)),
    )
    assign_material(strap, M_TEAM_TRIM)
    parent_keep_transform(strap, parent)
    meshes.append(strap)

    return PartResult(root=body, meshes=meshes)


@dataclass
class CargoBaySpec:
    name: str = "GatherDrone_Cargo"
    location: Vector = Vector((0.0, 0.0, 0.58))


def create_cargo_bay(spec: CargoBaySpec, parent: bpy.types.Object) -> PartResult:
    bay = create_box(spec.name, Vector((0.42, 0.42, 0.16)), spec.location)
    assign_material(bay, M_BODY)
    parent_keep_transform(bay, parent)

    led = create_box(
        f"{spec.name}_LED",
        Vector((0.36, 0.04, 0.04)),
        spec.location + Vector((0.0, 0.0, 0.1)),
    )
    assign_material(led, M_TEAM_LED)
    parent_keep_transform(led, parent)

    return PartResult(root=bay, meshes=[bay, led])


@dataclass
class PropellerSpec:
    name: str
    location: Vector


def create_corner_propeller(spec: PropellerSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    nacelle = create_cylinder(
        f"{spec.name}_Nacelle",
        0.055,
        0.08,
        spec.location + Vector((0.0, 0.0, -0.02)),
        segments=8,
        axis="Z",
    )
    assign_material(nacelle, M_BODY)
    parent_keep_transform(nacelle, parent)
    meshes.append(nacelle)

    ring = create_cylinder(
        f"{spec.name}_Ring",
        0.09,
        0.015,
        spec.location + Vector((0.0, 0.0, -0.06)),
        segments=12,
        axis="Z",
    )
    assign_material(ring, M_LIGHT)
    parent_keep_transform(ring, parent)
    meshes.append(ring)

    for index in range(4):
        angle = index * (math.pi * 0.5)
        blade = create_box(
            f"{spec.name}_Blade_{index}",
            Vector((0.018, 0.11, 0.012)),
            spec.location,
        )
        blade.rotation_euler = Euler((0.0, 0.0, angle), "XYZ")
        assign_material(blade, M_BODY)
        parent_keep_transform(blade, parent)
        meshes.append(blade)

    return PartResult(root=nacelle, meshes=meshes)


@dataclass
class SuctionIntakeSpec:
    name: str = "GatherDrone_Suction"
    location: Vector = Vector((0.0, 0.0, 0.0))


def create_suction_intake(spec: SuctionIntakeSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    housing = create_cylinder(
        f"{spec.name}_Housing",
        0.12,
        0.08,
        spec.location + Vector((0.0, 0.0, -0.02)),
        segments=10,
        axis="Z",
    )
    assign_material(housing, M_BODY)
    parent_keep_transform(housing, parent)
    meshes.append(housing)

    nozzle = create_cylinder(
        f"{spec.name}_Nozzle",
        0.085,
        0.14,
        spec.location + Vector((0.0, 0.0, -0.12)),
        segments=10,
        axis="Z",
    )
    assign_material(nozzle, M_BODY)
    parent_keep_transform(nozzle, parent)
    meshes.append(nozzle)

    ring = create_cylinder(
        f"{spec.name}_Ring",
        0.1,
        0.02,
        spec.location + Vector((0.0, 0.0, -0.2)),
        segments=12,
        axis="Z",
    )
    assign_material(ring, M_TEAM_LED)
    parent_keep_transform(ring, parent)
    meshes.append(ring)

    return PartResult(root=housing, meshes=meshes)
