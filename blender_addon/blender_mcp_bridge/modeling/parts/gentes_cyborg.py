from __future__ import annotations

import math
from dataclasses import dataclass

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import (
    M_BODY,
    M_FLESH,
    M_GLASS_DARK,
    M_TEAM_TRIM,
    assign_material,
)
from blender_mcp_bridge.modeling.mesh_utils import create_box, create_cylinder, create_icosphere
from blender_mcp_bridge.modeling.parts.hydraulic import HydraulicSpec, create_hydraulic_piston
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class CyborgTorsoSpec:
    name: str = "GentesCyborg_Torso"
    location: Vector = Vector((0.0, -0.04, 0.18))


def create_cyborg_torso(spec: CyborgTorsoSpec, parent: bpy.types.Object) -> PartResult:
    """Hunched heavy chest plate with vent ribs."""
    meshes: list[bpy.types.Object] = []

    chest = create_box(
        f"{spec.name}_Chest",
        Vector((0.5, 0.34, 0.4)),
        spec.location + Vector((0.0, 0.02, 0.06)),
    )
    assign_material(chest, M_BODY)
    parent_keep_transform(chest, parent)
    meshes.append(chest)

    belly = create_box(
        f"{spec.name}_Belly",
        Vector((0.42, 0.28, 0.22)),
        spec.location + Vector((0.0, -0.02, -0.1)),
    )
    belly.rotation_euler = Euler((0.12, 0.0, 0.0), "XYZ")
    assign_material(belly, M_BODY)
    parent_keep_transform(belly, parent)
    meshes.append(belly)

    for index, x_sign in enumerate((-1.0, 1.0)):
        rib = create_box(
            f"{spec.name}_Rib_{index}",
            Vector((0.04, 0.22, 0.28)),
            spec.location + Vector((x_sign * 0.14, 0.14, 0.02)),
        )
        rib.rotation_euler = Euler((0.0, 0.0, x_sign * 0.35), "XYZ")
        assign_material(rib, M_BODY)
        parent_keep_transform(rib, parent)
        meshes.append(rib)

    strap = create_box(
        f"{spec.name}_TeamStrap",
        Vector((0.46, 0.06, 0.08)),
        spec.location + Vector((0.0, 0.18, 0.22)),
    )
    assign_material(strap, M_TEAM_TRIM)
    parent_keep_transform(strap, parent)
    meshes.append(strap)

    return PartResult(root=chest, meshes=meshes)


@dataclass
class CyborgHeadSpec:
    name: str = "GentesCyborg_Head"
    location: Vector = Vector((0.0, 0.0, 0.52))


def create_cyborg_head(spec: CyborgHeadSpec, parent: bpy.types.Object) -> PartResult:
    """Bald flesh head with cybernetic eye scope (reference: ocular implant)."""
    meshes: list[bpy.types.Object] = []

    skull = create_icosphere(
        f"{spec.name}_Skull",
        0.13,
        spec.location + Vector((0.0, 0.0, 0.04)),
        subdivisions=2,
        scale=Vector((1.0, 0.95, 1.05)),
    )
    assign_material(skull, M_FLESH)
    parent_keep_transform(skull, parent)
    meshes.append(skull)

    jaw = create_box(
        f"{spec.name}_JawPlate",
        Vector((0.14, 0.12, 0.08)),
        spec.location + Vector((0.0, 0.02, -0.06)),
    )
    assign_material(jaw, M_BODY)
    parent_keep_transform(jaw, parent)
    meshes.append(jaw)

    scope = create_cylinder(
        f"{spec.name}_EyeScope",
        0.045,
        0.12,
        spec.location + Vector((0.1, 0.08, 0.05)),
        segments=8,
        axis="Y",
    )
    assign_material(scope, M_GLASS_DARK)
    parent_keep_transform(scope, parent)
    meshes.append(scope)

    for index in range(2):
        cable = create_cylinder(
            f"{spec.name}_Cable_{index}",
            0.012,
            0.16,
            spec.location + Vector((0.06 - index * 0.08, -0.02, -0.02 - index * 0.04)),
            segments=6,
            axis="Z",
        )
        cable.rotation_euler = Euler((0.35, 0.2, 0.15), "XYZ")
        assign_material(cable, M_BODY)
        parent_keep_transform(cable, parent)
        meshes.append(cable)

    return PartResult(root=skull, meshes=meshes)


def create_cyborg_pauldron(side: str, x_sign: float, parent: bpy.types.Object) -> list[bpy.types.Object]:
    meshes: list[bpy.types.Object] = []
    name = f"GentesCyborg_Pauldron_{side}"
    plate = create_box(
        name,
        Vector((0.22, 0.26, 0.18)),
        Vector((x_sign * 0.38, 0.0, 0.42)),
    )
    plate.rotation_euler = Euler((0.0, 0.0, x_sign * -0.22), "XYZ")
    assign_material(plate, M_BODY)
    parent_keep_transform(plate, parent)
    meshes.append(plate)

    tube = create_cylinder(
        f"{name}_Tube",
        0.035,
        0.22,
        Vector((x_sign * 0.28, 0.08, 0.28)),
        segments=8,
        axis="Y",
    )
    assign_material(tube, M_BODY)
    parent_keep_transform(tube, parent)
    meshes.append(tube)
    return meshes


@dataclass
class CyborgLegSpec:
    name: str
    x_sign: float = -1.0


def create_cyborg_heavy_leg(spec: CyborgLegSpec, pivot: bpy.types.Object) -> PartResult:
    """Long hydraulic leg — exaggerated stride for RTS walk readability."""
    meshes: list[bpy.types.Object] = []

    thigh = create_box(
        f"{spec.name}_Thigh",
        Vector((0.17, 0.22, 0.46)),
        Vector((spec.x_sign * 0.02, 0.05, -0.24)),
    )
    thigh.rotation_euler = Euler((0.2, 0.0, spec.x_sign * 0.08), "XYZ")
    assign_material(thigh, M_BODY)
    parent_keep_transform(thigh, pivot)
    meshes.append(thigh)

    knee = create_box(
        f"{spec.name}_KneeGuard",
        Vector((0.18, 0.14, 0.12)),
        Vector((spec.x_sign * 0.04, 0.04, -0.5)),
    )
    assign_material(knee, M_BODY)
    parent_keep_transform(knee, pivot)
    meshes.append(knee)

    shin = create_box(
        f"{spec.name}_Shin",
        Vector((0.15, 0.2, 0.42)),
        Vector((spec.x_sign * 0.03, 0.02, -0.72)),
    )
    shin.rotation_euler = Euler((-0.14, 0.0, spec.x_sign * 0.05), "XYZ")
    assign_material(shin, M_BODY)
    parent_keep_transform(shin, pivot)
    meshes.append(shin)

    ankle = create_cylinder(
        f"{spec.name}_Ankle",
        0.055,
        0.1,
        Vector((spec.x_sign * 0.03, 0.02, -0.96)),
        segments=8,
        axis="X",
    )
    assign_material(ankle, M_BODY)
    parent_keep_transform(ankle, pivot)
    meshes.append(ankle)

    foot = create_box(
        f"{spec.name}_Foot",
        Vector((0.22, 0.34, 0.07)),
        Vector((spec.x_sign * 0.02, 0.1, -1.06)),
    )
    assign_material(foot, M_BODY)
    parent_keep_transform(foot, pivot)
    meshes.append(foot)

    hyd = create_hydraulic_piston(
        HydraulicSpec(
            name=f"{spec.name}_Hydraulic",
            location=Vector((spec.x_sign * 0.11, 0.0, -0.42)),
            length=0.48,
            barrel_radius=0.03,
            rod_radius=0.017,
        ),
        pivot,
    )
    meshes.extend(hyd.meshes)

    return PartResult(root=thigh, meshes=meshes)


@dataclass
class MinigunArmSpec:
    name: str = "GentesCyborg_Gun"
    location: Vector = Vector((0.0, 0.0, 0.0))


def create_minigun_arm(spec: MinigunArmSpec, parent: bpy.types.Object) -> PartResult:
    """Right arm — long shoulder mount + six-barrel rotary cannon."""
    meshes: list[bpy.types.Object] = []

    shoulder = create_box(
        f"{spec.name}_Shoulder",
        Vector((0.14, 0.16, 0.18)),
        spec.location + Vector((0.0, -0.06, 0.1)),
    )
    assign_material(shoulder, M_BODY)
    parent_keep_transform(shoulder, parent)
    meshes.append(shoulder)

    upper = create_box(
        f"{spec.name}_Upper",
        Vector((0.12, 0.12, 0.32)),
        spec.location + Vector((0.0, 0.02, -0.08)),
    )
    upper.rotation_euler = Euler((0.2, 0.0, 0.0), "XYZ")
    assign_material(upper, M_BODY)
    parent_keep_transform(upper, parent)
    meshes.append(upper)

    elbow = create_cylinder(
        f"{spec.name}_Elbow",
        0.055,
        0.12,
        spec.location + Vector((0.0, 0.06, -0.28)),
        segments=8,
        axis="X",
    )
    assign_material(elbow, M_BODY)
    parent_keep_transform(elbow, parent)
    meshes.append(elbow)

    housing = create_box(
        f"{spec.name}_Housing",
        Vector((0.18, 0.26, 0.16)),
        spec.location + Vector((0.0, 0.02, -0.36)),
    )
    assign_material(housing, M_BODY)
    parent_keep_transform(housing, parent)
    meshes.append(housing)

    cluster_center = spec.location + Vector((0.0, 0.24, -0.36))
    barrel_len = 0.34
    barrel_r = 0.024
    ring_r = 0.075
    for index in range(6):
        angle = index * (math.pi * 2.0 / 6.0)
        offset = Vector((math.cos(angle) * ring_r, 0.0, math.sin(angle) * ring_r))
        barrel = create_cylinder(
            f"{spec.name}_Barrel_{index}",
            barrel_r,
            barrel_len,
            cluster_center + offset,
            segments=6,
            axis="Y",
        )
        assign_material(barrel, M_BODY)
        parent_keep_transform(barrel, parent)
        meshes.append(barrel)

    collar = create_cylinder(
        f"{spec.name}_Collar",
        0.1,
        0.07,
        cluster_center + Vector((0.0, -0.08, 0.0)),
        segments=10,
        axis="Y",
    )
    assign_material(collar, M_BODY)
    parent_keep_transform(collar, parent)
    meshes.append(collar)

    return PartResult(root=shoulder, meshes=meshes)


@dataclass
class RifleArmSpec:
    name: str = "GentesCyborg_Arm_L"
    x_sign: float = -1.0
    location: Vector = Vector((0.0, 0.0, 0.0))


def create_exposed_rifle_arm(spec: RifleArmSpec, parent: bpy.types.Object) -> PartResult:
    """Left skeletal arm — long segments + rail rifle."""
    meshes: list[bpy.types.Object] = []
    base = spec.location

    shoulder = create_box(
        f"{spec.name}_Shoulder",
        Vector((0.14, 0.14, 0.16)),
        base + Vector((spec.x_sign * 0.02, -0.04, 0.1)),
    )
    assign_material(shoulder, M_BODY)
    parent_keep_transform(shoulder, parent)
    meshes.append(shoulder)

    upper = create_box(
        f"{spec.name}_Upper",
        Vector((0.1, 0.1, 0.34)),
        base + Vector((spec.x_sign * 0.05, 0.0, -0.06)),
    )
    upper.rotation_euler = Euler((0.18, 0.0, spec.x_sign * 0.22), "XYZ")
    assign_material(upper, M_BODY)
    parent_keep_transform(upper, parent)
    meshes.append(upper)

    elbow = create_cylinder(
        f"{spec.name}_Elbow",
        0.05,
        0.11,
        base + Vector((spec.x_sign * 0.09, 0.06, -0.28)),
        segments=8,
        axis="X",
    )
    assign_material(elbow, M_BODY)
    parent_keep_transform(elbow, parent)
    meshes.append(elbow)

    forearm = create_box(
        f"{spec.name}_Forearm",
        Vector((0.08, 0.08, 0.3)),
        base + Vector((spec.x_sign * 0.11, 0.1, -0.42)),
    )
    forearm.rotation_euler = Euler((-0.32, 0.0, spec.x_sign * 0.12), "XYZ")
    assign_material(forearm, M_BODY)
    parent_keep_transform(forearm, parent)
    meshes.append(forearm)

    wrist = create_box(
        f"{spec.name}_Wrist",
        Vector((0.09, 0.09, 0.08)),
        base + Vector((spec.x_sign * 0.13, 0.14, -0.58)),
    )
    assign_material(wrist, M_BODY)
    parent_keep_transform(wrist, parent)
    meshes.append(wrist)

    rifle = create_cylinder(
        f"{spec.name}_Rifle",
        0.03,
        0.52,
        base + Vector((spec.x_sign * 0.14, 0.3, -0.52)),
        segments=8,
        axis="Y",
    )
    rifle.rotation_euler = Euler((0.08, 0.0, spec.x_sign * 0.06), "XYZ")
    assign_material(rifle, M_BODY)
    parent_keep_transform(rifle, parent)
    meshes.append(rifle)

    for index in range(4):
        wire = create_cylinder(
            f"{spec.name}_Wire_{index}",
            0.009,
            0.18,
            base + Vector((spec.x_sign * (0.03 + index * 0.025), 0.02, -0.12 - index * 0.08)),
            segments=4,
            axis="Z",
        )
        wire.rotation_euler = Euler((0.45 + index * 0.08, 0.0, spec.x_sign * 0.35), "XYZ")
        assign_material(wire, M_BODY)
        parent_keep_transform(wire, parent)
        meshes.append(wire)

    return PartResult(root=shoulder, meshes=meshes)
