from __future__ import annotations

import math
from dataclasses import dataclass

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import create_pivot_empty, parent_keep_transform
from blender_mcp_bridge.modeling.design.summit_zenox_ze import ZE_TAIL_COUNT
from blender_mcp_bridge.modeling.materials import M_TEAM_LED, M_ZENOX_EYE, M_ZENOX_FLESH, M_ZENOX_MASK, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box, create_cylinder, create_icosphere
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class ZeHeadSpec:
    name: str = "ZenoxZe_Head"
    location: Vector = Vector((0.0, 0.38, 0.52))


def create_ze_head(spec: ZeHeadSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    head = create_icosphere(
        spec.name,
        0.34,
        spec.location,
        subdivisions=2,
        scale=Vector((0.92, 1.05, 0.88)),
    )
    assign_material(head, M_ZENOX_FLESH)
    parent_keep_transform(head, parent)
    meshes.append(head)

    mask = create_box(
        f"{spec.name}_Mask",
        Vector((0.52, 0.18, 0.22)),
        spec.location + Vector((0.0, 0.12, 0.02)),
    )
    assign_material(mask, M_ZENOX_MASK)
    parent_keep_transform(mask, parent)
    meshes.append(mask)

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        eye = create_box(
            f"ZenoxZe_Eye_{side}",
            Vector((0.2, 0.06, 0.1)),
            spec.location + Vector((x_sign * 0.14, 0.2, 0.06)),
        )
        eye.rotation_euler = Euler((0.12, 0.35 * x_sign, -0.42 * x_sign), "XYZ")
        assign_material(eye, M_ZENOX_EYE)
        parent_keep_transform(eye, parent)
        meshes.append(eye)

    acrosome = create_icosphere(
        "ZenoxZe_Acrosome",
        0.1,
        spec.location + Vector((0.0, 0.28, 0.02)),
        subdivisions=1,
        scale=Vector((0.85, 1.1, 0.75)),
    )
    assign_material(acrosome, M_ZENOX_FLESH)
    parent_keep_transform(acrosome, parent)
    meshes.append(acrosome)

    return PartResult(root=head, meshes=meshes)


@dataclass
class ZeBodySpec:
    name: str = "ZenoxZe_BodyMid"
    location: Vector = Vector((0.0, 0.02, 0.34))


def create_ze_body_mid(spec: ZeBodySpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    body = create_icosphere(
        spec.name,
        0.28,
        spec.location,
        subdivisions=2,
        scale=Vector((0.95, 1.15, 0.82)),
    )
    assign_material(body, M_ZENOX_FLESH)
    parent_keep_transform(body, parent)
    meshes.append(body)

    glow = create_icosphere(
        "ZenoxZe_BioGlow",
        0.05,
        spec.location + Vector((0.0, -0.08, 0.08)),
        subdivisions=1,
    )
    assign_material(glow, M_TEAM_LED)
    parent_keep_transform(glow, parent)
    meshes.append(glow)

    return PartResult(root=body, meshes=meshes)


@dataclass
class FlagellumSpec:
    name: str
    base_location: Vector
    yaw_rad: float


def create_flagellum(spec: FlagellumSpec, parent: bpy.types.Object) -> PartResult:
    """One whiplash tail: pivot + two tapered segments trailing -Y."""
    meshes: list[bpy.types.Object] = []

    pivot = create_pivot_empty(spec.name, spec.base_location, parent)
    pivot.rotation_euler[2] = spec.yaw_rad

    seg_a = create_cylinder(
        f"{spec.name}_A",
        0.045,
        0.42,
        Vector((0.0, -0.21, 0.0)),
        segments=6,
        axis="Y",
    )
    seg_a.rotation_euler = Euler((0.18, 0.0, 0.0), "XYZ")
    assign_material(seg_a, M_ZENOX_FLESH)
    parent_keep_transform(seg_a, pivot)
    meshes.append(seg_a)

    seg_b = create_cylinder(
        f"{spec.name}_B",
        0.028,
        0.32,
        Vector((0.0, -0.48, -0.02)),
        segments=6,
        axis="Y",
    )
    seg_b.rotation_euler = Euler((0.22, 0.0, 0.0), "XYZ")
    assign_material(seg_b, M_ZENOX_FLESH)
    parent_keep_transform(seg_b, pivot)
    meshes.append(seg_b)

    tip = create_icosphere(
        f"{spec.name}_Tip",
        0.03,
        Vector((0.0, -0.66, -0.03)),
        subdivisions=1,
    )
    assign_material(tip, M_ZENOX_FLESH)
    parent_keep_transform(tip, pivot)
    meshes.append(tip)

    return PartResult(root=pivot, meshes=meshes)


def create_ze_flagella(parent: bpy.types.Object, tail_count: int = ZE_TAIL_COUNT) -> tuple[list[bpy.types.Object], list[str]]:
    meshes: list[bpy.types.Object] = []
    pivot_names: list[str] = []
    attach_y = -0.28
    attach_z = 0.3
    ring_radius = 0.11

    for index in range(tail_count):
        yaw = index * (2.0 * math.pi / tail_count)
        offset_x = math.cos(yaw) * ring_radius
        offset_z = math.sin(yaw) * ring_radius * 0.55
        name = f"ZenoxZe_Tail_{index:02d}"
        part = create_flagellum(
            FlagellumSpec(
                name=name,
                base_location=Vector((offset_x, attach_y, attach_z + offset_z)),
                yaw_rad=yaw,
            ),
            parent,
        )
        meshes.extend(part.meshes)
        pivot_names.append(name)

    return meshes, pivot_names
