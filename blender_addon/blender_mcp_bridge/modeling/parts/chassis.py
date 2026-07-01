from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, M_LIGHT, M_TEAM_TRIM, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box, create_cylinder
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class ChassisSpec:
    name: str = "Bobcat_Chassis"
    width: float = 2.15
    length: float = 2.65
    height: float = 0.48
    location: Vector = Vector((0.0, -0.15, 0.0))


def create_chassis(spec: ChassisSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    deck = create_box(
        spec.name,
        Vector((spec.width, spec.length, spec.height)),
        spec.location + Vector((0.0, 0.0, spec.height * 0.5)),
    )
    assign_material(deck, M_BODY)
    parent_keep_transform(deck, parent)
    meshes.append(deck)

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        rail = create_box(
            f"{spec.name}_Rail_{side}",
            Vector((0.14, spec.length * 0.92, spec.height * 0.55)),
            spec.location
            + Vector((x_sign * (spec.width * 0.5 + 0.05), 0.0, spec.height * 0.72)),
        )
        assign_material(rail, M_BODY)
        parent_keep_transform(rail, parent)
        meshes.append(rail)

    trim = create_box(
        "Bobcat_TeamTrim",
        Vector((spec.width + 0.08, spec.length + 0.06, 0.1)),
        spec.location + Vector((0.0, 0.0, spec.height + 0.02)),
    )
    assign_material(trim, M_TEAM_TRIM)
    parent_keep_transform(trim, parent)
    meshes.append(trim)

    return PartResult(root=deck, meshes=meshes)


@dataclass
class FenderSpec:
    name: str
    location: Vector
    size: Vector = Vector((0.28, 0.75, 0.35))


def create_fender(spec: FenderSpec, parent: bpy.types.Object) -> PartResult:
    panel = create_box(spec.name, spec.size, spec.location + Vector((0.0, 0.0, spec.size.z * 0.5)))
    assign_material(panel, M_BODY)
    parent_keep_transform(panel, parent)
    return PartResult(root=panel, meshes=[panel])


@dataclass
class ExhaustSpec:
    name: str = "Bobcat_Exhaust"
    location: Vector = Vector((0.55, -1.35, 0.95))


def create_exhaust(spec: ExhaustSpec, parent: bpy.types.Object) -> PartResult:
    stack = create_cylinder(
        spec.name,
        0.09,
        0.42,
        spec.location,
        segments=6,
        axis="Z",
    )
    assign_material(stack, M_BODY)
    parent_keep_transform(stack, parent)
    cap = create_box(
        f"{spec.name}_Cap",
        Vector((0.16, 0.16, 0.06)),
        spec.location + Vector((0.0, 0.0, 0.24)),
    )
    assign_material(cap, M_BODY)
    parent_keep_transform(cap, parent)
    return PartResult(root=stack, meshes=[stack, cap])


@dataclass
class HeadlightSpec:
    name: str
    location: Vector


def create_headlight(spec: HeadlightSpec, parent: bpy.types.Object) -> PartResult:
    housing = create_box(
        spec.name,
        Vector((0.22, 0.14, 0.18)),
        spec.location,
    )
    assign_material(housing, M_BODY)
    parent_keep_transform(housing, parent)

    lens = create_box(
        f"{spec.name}_Lens",
        Vector((0.14, 0.06, 0.12)),
        spec.location + Vector((0.0, 0.05, 0.0)),
    )
    assign_material(lens, M_LIGHT)
    parent_keep_transform(lens, parent)
    return PartResult(root=housing, meshes=[housing, lens])


@dataclass
class ArmorPanelSpec:
    name: str
    location: Vector
    size: Vector


def create_armor_panel(spec: ArmorPanelSpec, parent: bpy.types.Object) -> PartResult:
    panel = create_box(spec.name, spec.size, spec.location)
    assign_material(panel, M_BODY)
    parent_keep_transform(panel, parent)
    return PartResult(root=panel, meshes=[panel])


@dataclass
class GrilleSpec:
    name: str = "Bobcat_Grille"
    location: Vector = Vector((0.0, -1.72, 0.55))


def create_grille(spec: GrilleSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []
    for index in range(4):
        slat = create_box(
            f"{spec.name}_Slat_{index}",
            Vector((1.35, 0.06, 0.08)),
            spec.location + Vector((0.0, 0.0, index * 0.1)),
        )
        assign_material(slat, M_BODY)
        parent_keep_transform(slat, parent)
        meshes.append(slat)
    return PartResult(root=meshes[0], meshes=meshes)
