from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, M_GLASS_DARK, M_TEAM_LED, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box, create_cylinder
from blender_mcp_bridge.modeling.parts.hydraulic import HydraulicSpec, create_hydraulic_piston
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class TwinShieldsSpec:
    name: str = "ServoMk0_Shield"
    shield_width: float = 0.26
    shield_height: float = 0.44
    shield_depth: float = 0.11
    gap: float = 0.14
    forward_y: float = 0.36
    center_z: float = 0.82
    slats_per_shield: int = 4


def create_twin_ballistic_shields(spec: TwinShieldsSpec, parent: bpy.types.Object) -> PartResult:
    """Twin frontal shields with narrow central firing slit for the cannon."""
    meshes: list[bpy.types.Object] = []
    half_gap = spec.gap * 0.5
    offset_x = half_gap + spec.shield_width * 0.5

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        plate = create_box(
            f"{spec.name}_{side}_Plate",
            Vector((spec.shield_width, spec.shield_depth, spec.shield_height)),
            Vector((x_sign * offset_x, spec.forward_y, spec.center_z)),
        )
        plate.rotation_euler = Euler((0.0, 0.0, x_sign * 0.1), "XYZ")
        assign_material(plate, M_BODY)
        parent_keep_transform(plate, parent)
        meshes.append(plate)

        cheek = create_box(
            f"{spec.name}_{side}_Cheek",
            Vector((spec.shield_width * 0.92, spec.shield_depth * 0.55, spec.shield_height * 0.22)),
            Vector((x_sign * offset_x, spec.forward_y + spec.shield_depth * 0.18, spec.center_z - spec.shield_height * 0.28)),
        )
        cheek.rotation_euler = Euler((0.18, 0.0, x_sign * 0.12), "XYZ")
        assign_material(cheek, M_BODY)
        parent_keep_transform(cheek, parent)
        meshes.append(cheek)

        slat_h = spec.shield_height / (spec.slats_per_shield * 1.8)
        for index in range(spec.slats_per_shield):
            z = spec.center_z - spec.shield_height * 0.34 + index * (spec.shield_height / spec.slats_per_shield)
            slat = create_box(
                f"{spec.name}_{side}_Slat_{index}",
                Vector((spec.shield_width * 0.82, spec.shield_depth * 0.28, slat_h)),
                Vector((x_sign * offset_x, spec.forward_y + spec.shield_depth * 0.2, z)),
            )
            assign_material(slat, M_BODY)
            parent_keep_transform(slat, parent)
            meshes.append(slat)

        led = create_box(
            f"{spec.name}_{side}_LED",
            Vector((0.04, spec.shield_depth * 0.45, spec.shield_height * 0.85)),
            Vector((x_sign * (offset_x + spec.shield_width * 0.44), spec.forward_y + spec.shield_depth * 0.12, spec.center_z)),
        )
        assign_material(led, M_TEAM_LED)
        parent_keep_transform(led, parent)
        meshes.append(led)

    slit = create_box(
        f"{spec.name}_Slit",
        Vector((spec.gap * 0.85, spec.shield_depth * 0.65, spec.shield_height * 0.18)),
        Vector((0.0, spec.forward_y + spec.shield_depth * 0.12, spec.center_z - spec.shield_height * 0.08)),
    )
    assign_material(slit, M_GLASS_DARK)
    parent_keep_transform(slit, parent)
    meshes.append(slit)

    return PartResult(root=meshes[0], meshes=meshes)


@dataclass
class GunBarrelSpec:
    name: str = "ServoMk0_Gun_Barrel"
    radius: float = 0.038
    length: float = 0.32
    location: Vector = Vector((0.0, 0.52, 0.8))


def create_gun_barrel(spec: GunBarrelSpec, parent: bpy.types.Object) -> PartResult:
    barrel = create_cylinder(
        spec.name,
        spec.radius,
        spec.length,
        spec.location,
        segments=8,
        axis="Y",
    )
    assign_material(barrel, M_BODY)
    parent_keep_transform(barrel, parent)

    collar = create_cylinder(
        f"{spec.name}_Collar",
        spec.radius * 1.55,
        0.08,
        spec.location + Vector((0.0, -0.04, 0.0)),
        segments=8,
        axis="Y",
    )
    assign_material(collar, M_BODY)
    parent_keep_transform(collar, parent)

    return PartResult(root=barrel, meshes=[barrel, collar])


@dataclass
class MotorcycleTorsoSpec:
    name: str = "ServoMk0_Torso"
    location: Vector = Vector((0.0, -0.18, 0.78))


def create_motorcycle_torso(spec: MotorcycleTorsoSpec, parent: bpy.types.Object) -> PartResult:
    """Low-profile motorcycle-inspired armored torso."""
    meshes: list[bpy.types.Object] = []

    tank = create_box(
        f"{spec.name}_Tank",
        Vector((0.44, 0.52, 0.24)),
        spec.location + Vector((0.0, 0.0, 0.08)),
    )
    assign_material(tank, M_BODY)
    parent_keep_transform(tank, parent)
    meshes.append(tank)

    saddle = create_box(
        f"{spec.name}_Saddle",
        Vector((0.36, 0.28, 0.14)),
        spec.location + Vector((0.0, -0.16, 0.2)),
    )
    saddle.rotation_euler = Euler((-0.22, 0.0, 0.0), "XYZ")
    assign_material(saddle, M_BODY)
    parent_keep_transform(saddle, parent)
    meshes.append(saddle)

    shoulder_l = create_box(
        f"{spec.name}_Shoulder_L",
        Vector((0.12, 0.18, 0.16)),
        spec.location + Vector((-0.28, 0.08, 0.12)),
    )
    shoulder_l.rotation_euler = Euler((0.0, 0.0, 0.35), "XYZ")
    assign_material(shoulder_l, M_BODY)
    parent_keep_transform(shoulder_l, parent)
    meshes.append(shoulder_l)

    shoulder_r = create_box(
        f"{spec.name}_Shoulder_R",
        Vector((0.12, 0.18, 0.16)),
        spec.location + Vector((0.28, 0.08, 0.12)),
    )
    shoulder_r.rotation_euler = Euler((0.0, 0.0, -0.35), "XYZ")
    assign_material(shoulder_r, M_BODY)
    parent_keep_transform(shoulder_r, parent)
    meshes.append(shoulder_r)

    return PartResult(root=tank, meshes=meshes)


@dataclass
class EngineCompartmentSpec:
    name: str = "ServoMk0_Engine"
    location: Vector = Vector((0.0, -0.42, 0.68))


def create_engine_compartment(spec: EngineCompartmentSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    block = create_box(
        f"{spec.name}_Block",
        Vector((0.38, 0.34, 0.28)),
        spec.location,
    )
    assign_material(block, M_BODY)
    parent_keep_transform(block, parent)
    meshes.append(block)

    for index in range(3):
        vent = create_box(
            f"{spec.name}_Vent_{index}",
            Vector((0.32, 0.05, 0.06)),
            spec.location + Vector((0.0, -0.12 + index * 0.08, 0.1)),
        )
        assign_material(vent, M_BODY)
        parent_keep_transform(vent, parent)
        meshes.append(vent)

    exhaust = create_cylinder(
        f"{spec.name}_Exhaust",
        0.04,
        0.14,
        spec.location + Vector((0.16, -0.2, 0.12)),
        segments=6,
        axis="Y",
    )
    assign_material(exhaust, M_BODY)
    parent_keep_transform(exhaust, parent)
    meshes.append(exhaust)

    return PartResult(root=block, meshes=meshes)


@dataclass
class CombatChassisSpec:
    name: str = "ServoMk0_Chassis"
    location: Vector = Vector((0.0, -0.08, 0.62))


def create_combat_chassis(spec: CombatChassisSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    pelvis = create_box(
        spec.name,
        Vector((0.52, 0.38, 0.16)),
        spec.location,
    )
    assign_material(pelvis, M_BODY)
    parent_keep_transform(pelvis, parent)
    meshes.append(pelvis)

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        rail = create_box(
            f"{spec.name}_Rail_{side}",
            Vector((0.1, 0.42, 0.1)),
            spec.location + Vector((x_sign * 0.28, -0.02, -0.02)),
        )
        assign_material(rail, M_BODY)
        parent_keep_transform(rail, parent)
        meshes.append(rail)

    return PartResult(root=pelvis, meshes=meshes)


@dataclass
class DigitigradeLegSpec:
    name: str
    x_sign: float


def create_digitigrade_leg(spec: DigitigradeLegSpec, pivot: bpy.types.Object) -> PartResult:
    """Reverse-jointed walker leg with hydraulic actuator."""
    meshes: list[bpy.types.Object] = []
    side = "L" if spec.x_sign < 0 else "R"

    hip_armor = create_box(
        f"ServoMk0_Leg_{side}_Hip",
        Vector((0.14, 0.16, 0.12)),
        Vector((spec.x_sign * 0.02, 0.0, -0.02)),
    )
    assign_material(hip_armor, M_BODY)
    parent_keep_transform(hip_armor, pivot)
    meshes.append(hip_armor)

    thigh = create_box(
        f"ServoMk0_Leg_{side}_Thigh",
        Vector((0.13, 0.16, 0.34)),
        Vector((spec.x_sign * 0.03, 0.04, -0.2)),
    )
    thigh.rotation_euler = Euler((0.62, 0.0, spec.x_sign * 0.1), "XYZ")
    assign_material(thigh, M_BODY)
    parent_keep_transform(thigh, pivot)
    meshes.append(thigh)

    shin = create_box(
        f"ServoMk0_Leg_{side}_Shin",
        Vector((0.1, 0.12, 0.32)),
        Vector((spec.x_sign * 0.02, -0.06, -0.46)),
    )
    shin.rotation_euler = Euler((-0.82, 0.0, spec.x_sign * 0.06), "XYZ")
    assign_material(shin, M_BODY)
    parent_keep_transform(shin, pivot)
    meshes.append(shin)

    knee_guard = create_box(
        f"ServoMk0_Leg_{side}_KneeGuard",
        Vector((0.11, 0.1, 0.1)),
        Vector((spec.x_sign * 0.08, -0.02, -0.38)),
    )
    assign_material(knee_guard, M_BODY)
    parent_keep_transform(knee_guard, pivot)
    meshes.append(knee_guard)

    foot = create_box(
        f"ServoMk0_Leg_{side}_Foot",
        Vector((0.12, 0.28, 0.07)),
        Vector((spec.x_sign * 0.02, 0.1, -0.62)),
    )
    foot.rotation_euler = Euler((0.05, 0.0, 0.0), "XYZ")
    assign_material(foot, M_BODY)
    parent_keep_transform(foot, pivot)
    meshes.append(foot)

    heel = create_box(
        f"ServoMk0_Leg_{side}_Heel",
        Vector((0.05, 0.14, 0.04)),
        Vector((spec.x_sign * 0.02, -0.1, -0.64)),
    )
    assign_material(heel, M_BODY)
    parent_keep_transform(heel, pivot)
    meshes.append(heel)

    knee_led = create_box(
        f"ServoMk0_Leg_{side}_KneeLED",
        Vector((0.05, 0.04, 0.05)),
        Vector((spec.x_sign * 0.09, 0.0, -0.36)),
    )
    assign_material(knee_led, M_TEAM_LED)
    parent_keep_transform(knee_led, pivot)
    meshes.append(knee_led)

    hyd = create_hydraulic_piston(
        HydraulicSpec(
            name=f"ServoMk0_Leg_{side}_Hydraulic",
            location=Vector((spec.x_sign * 0.1, 0.02, -0.18)),
            length=0.42,
            barrel_radius=0.028,
            rod_radius=0.018,
            tilt_x=-0.48,
        ),
        pivot,
    )
    meshes.extend(hyd.meshes)

    return PartResult(root=pivot, meshes=meshes)
