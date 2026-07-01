from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, M_LIGHT, M_TEAM_TRIM, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_box, create_cylinder
from blender_mcp_bridge.modeling.types import PartResult

# Three road wheels per side, evenly spaced along the track run (6 total).
_ROADWHEEL_Y_OFFSETS = (-1.05, 0.0, 1.05)


@dataclass
class TrackedHullSpec:
    name: str = "JaguarAFV_Hull"
    width: float = 2.35
    length: float = 4.05
    height: float = 0.52
    location: Vector = Vector((0.0, 0.05, 0.0))


def create_tracked_hull(spec: TrackedHullSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    deck = create_box(
        spec.name,
        Vector((spec.width, spec.length, spec.height)),
        spec.location + Vector((0.0, 0.0, spec.height * 0.5)),
    )
    assign_material(deck, M_BODY)
    parent_keep_transform(deck, parent)
    meshes.append(deck)

    glacis = create_box(
        f"{spec.name}_Glacis",
        Vector((spec.width * 0.88, 0.55, 0.38)),
        spec.location + Vector((0.0, -spec.length * 0.42, spec.height + 0.12)),
    )
    assign_material(glacis, M_BODY)
    parent_keep_transform(glacis, parent)
    meshes.append(glacis)

    fender_height = spec.height + 0.18
    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        track_x = x_sign * (spec.width * 0.5 + 0.12)
        track = create_box(
            f"JaguarAFV_Track_{side}",
            Vector((0.34, spec.length * 0.96, 0.42)),
            spec.location + Vector((track_x, 0.0, spec.height * 0.38)),
        )
        assign_material(track, M_BODY)
        parent_keep_transform(track, parent)
        meshes.append(track)

        upper_run = create_box(
            f"JaguarAFV_TrackUpper_{side}",
            Vector((0.22, spec.length * 0.88, 0.08)),
            spec.location + Vector((track_x, 0.0, spec.height * 0.78)),
        )
        assign_material(upper_run, M_BODY)
        parent_keep_transform(upper_run, parent)
        meshes.append(upper_run)

        for index, y_offset in enumerate(_ROADWHEEL_Y_OFFSETS):
            roadwheel = create_cylinder(
                f"JaguarAFV_Roadwheel_{side}_{index}",
                radius=0.24,
                depth=0.2,
                location=spec.location + Vector((track_x, y_offset, 0.2)),
                axis="X",
                segments=10,
            )
            assign_material(roadwheel, M_BODY)
            parent_keep_transform(roadwheel, parent)
            meshes.append(roadwheel)

            hub = create_cylinder(
                f"JaguarAFV_RoadwheelHub_{side}_{index}",
                radius=0.1,
                depth=0.22,
                location=spec.location + Vector((track_x, y_offset, 0.2)),
                axis="X",
                segments=8,
            )
            assign_material(hub, M_TEAM_TRIM)
            parent_keep_transform(hub, parent)
            meshes.append(hub)

        idler = create_cylinder(
            f"JaguarAFV_Idler_{side}",
            radius=0.2,
            depth=0.16,
            location=spec.location + Vector((track_x, -spec.length * 0.44, 0.22)),
            axis="X",
            segments=10,
        )
        assign_material(idler, M_BODY)
        parent_keep_transform(idler, parent)
        meshes.append(idler)

        sprocket = create_cylinder(
            f"JaguarAFV_Sprocket_{side}",
            radius=0.21,
            depth=0.18,
            location=spec.location + Vector((track_x, spec.length * 0.44, 0.22)),
            axis="X",
            segments=10,
        )
        assign_material(sprocket, M_BODY)
        parent_keep_transform(sprocket, parent)
        meshes.append(sprocket)

    trim = create_box(
        "JaguarAFV_TeamTrim",
        Vector((spec.width + 0.06, spec.length * 0.72, 0.08)),
        spec.location + Vector((0.0, 0.08, fender_height)),
    )
    assign_material(trim, M_TEAM_TRIM)
    parent_keep_transform(trim, parent)
    meshes.append(trim)

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        light = create_box(
            f"JaguarAFV_Headlight_{side}",
            Vector((0.12, 0.1, 0.1)),
            spec.location + Vector((x_sign * 0.52, -spec.length * 0.46, spec.height + 0.08)),
        )
        assign_material(light, M_LIGHT)
        parent_keep_transform(light, parent)
        meshes.append(light)

    return PartResult(root=deck, meshes=meshes)


@dataclass
class AfvTurretSpec:
    name: str = "JaguarAFV_TurretMesh"
    radius: float = 0.62
    height: float = 0.34
    location: Vector = Vector((0.0, 0.0, 0.0))


def create_afv_turret(spec: AfvTurretSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    basket = create_cylinder(
        spec.name,
        radius=spec.radius,
        depth=spec.height,
        location=spec.location + Vector((0.0, 0.0, spec.height * 0.5)),
        segments=10,
    )
    assign_material(basket, M_BODY)
    parent_keep_transform(basket, parent)
    meshes.append(basket)

    bustle = create_box(
        f"{spec.name}_Bustle",
        Vector((0.52, 0.48, 0.22)),
        spec.location + Vector((0.0, -0.18, spec.height * 0.72)),
    )
    assign_material(bustle, M_BODY)
    parent_keep_transform(bustle, parent)
    meshes.append(bustle)

    commander_cupola = create_cylinder(
        f"{spec.name}_Cupola",
        radius=0.18,
        depth=0.12,
        location=spec.location + Vector((0.0, -0.08, spec.height + 0.04)),
        segments=8,
    )
    assign_material(commander_cupola, M_BODY)
    parent_keep_transform(commander_cupola, parent)
    meshes.append(commander_cupola)

    return PartResult(root=basket, meshes=meshes)


@dataclass
class AfvCannonSpec:
    name: str = "JaguarAFV_CannonMesh"
    length: float = 1.42
    location: Vector = Vector((0.0, 0.0, 0.0))


def create_afv_cannon(spec: AfvCannonSpec, parent: bpy.types.Object) -> PartResult:
    """Main gun built backward from muzzle pivot (+Y forward in local = toward -Y build)."""
    meshes: list[bpy.types.Object] = []
    base = spec.location

    muzzle_brake = create_cylinder(
        f"{spec.name}_MuzzleBrake",
        radius=0.095,
        depth=0.16,
        location=base + Vector((0.0, -0.08, 0.0)),
        axis="Y",
        segments=10,
    )
    assign_material(muzzle_brake, M_BODY)
    parent_keep_transform(muzzle_brake, parent)
    meshes.append(muzzle_brake)

    muzzle_brake_port = create_box(
        f"{spec.name}_MuzzlePorts",
        Vector((0.14, 0.06, 0.1)),
        base + Vector((0.0, -0.08, 0.0)),
    )
    assign_material(muzzle_brake_port, M_BODY)
    parent_keep_transform(muzzle_brake_port, parent)
    meshes.append(muzzle_brake_port)

    forward_barrel = create_cylinder(
        f"{spec.name}_BarrelForward",
        radius=0.058,
        depth=0.42,
        location=base + Vector((0.0, -0.37, 0.0)),
        axis="Y",
        segments=10,
    )
    assign_material(forward_barrel, M_BODY)
    parent_keep_transform(forward_barrel, parent)
    meshes.append(forward_barrel)

    fume_extractor = create_cylinder(
        f"{spec.name}_FumeExtractor",
        radius=0.082,
        depth=0.18,
        location=base + Vector((0.0, -0.58, 0.0)),
        axis="Y",
        segments=10,
    )
    assign_material(fume_extractor, M_BODY)
    parent_keep_transform(fume_extractor, parent)
    meshes.append(fume_extractor)

    thermal_sleeve = create_cylinder(
        f"{spec.name}_ThermalSleeve",
        radius=0.072,
        depth=0.48,
        location=base + Vector((0.0, -0.92, 0.0)),
        axis="Y",
        segments=10,
    )
    assign_material(thermal_sleeve, M_TEAM_TRIM)
    parent_keep_transform(thermal_sleeve, parent)
    meshes.append(thermal_sleeve)

    main_barrel = create_cylinder(
        f"{spec.name}_BarrelMain",
        radius=0.055,
        depth=0.38,
        location=base + Vector((0.0, -1.22, 0.0)),
        axis="Y",
        segments=10,
    )
    assign_material(main_barrel, M_BODY)
    parent_keep_transform(main_barrel, parent)
    meshes.append(main_barrel)

    breech = create_box(
        f"{spec.name}_Breech",
        Vector((0.22, 0.28, 0.18)),
        base + Vector((0.0, -1.38, 0.02)),
    )
    assign_material(breech, M_BODY)
    parent_keep_transform(breech, parent)
    meshes.append(breech)

    recoil_cylinder = create_cylinder(
        f"{spec.name}_Recoil",
        radius=0.045,
        depth=0.32,
        location=base + Vector((0.12, -1.34, -0.04)),
        axis="Y",
        segments=8,
    )
    assign_material(recoil_cylinder, M_BODY)
    parent_keep_transform(recoil_cylinder, parent)
    meshes.append(recoil_cylinder)

    mantlet = create_box(
        f"{spec.name}_Mantlet",
        Vector((0.38, 0.22, 0.24)),
        base + Vector((0.0, -1.48, 0.0)),
    )
    assign_material(mantlet, M_BODY)
    parent_keep_transform(mantlet, parent)
    meshes.append(mantlet)

    return PartResult(root=muzzle_brake, meshes=meshes)


@dataclass
class AfvCoaxSpec:
    name: str = "JaguarAFV_CoaxMesh"
    length: float = 0.72
    location: Vector = Vector((0.0, 0.0, 0.0))


def create_afv_coax(spec: AfvCoaxSpec, parent: bpy.types.Object) -> PartResult:
    """Coax MG built backward from muzzle pivot."""
    meshes: list[bpy.types.Object] = []
    base = spec.location

    flash_hider = create_cylinder(
        f"{spec.name}_FlashHider",
        radius=0.038,
        depth=0.08,
        location=base + Vector((0.0, -0.04, 0.0)),
        axis="Y",
        segments=8,
    )
    assign_material(flash_hider, M_BODY)
    parent_keep_transform(flash_hider, parent)
    meshes.append(flash_hider)

    barrel = create_cylinder(
        f"{spec.name}_Barrel",
        radius=0.024,
        depth=0.46,
        location=base + Vector((0.0, -0.31, 0.0)),
        axis="Y",
        segments=8,
    )
    assign_material(barrel, M_BODY)
    parent_keep_transform(barrel, parent)
    meshes.append(barrel)

    gas_block = create_box(
        f"{spec.name}_GasBlock",
        Vector((0.06, 0.08, 0.05)),
        base + Vector((0.0, -0.48, 0.0)),
    )
    assign_material(gas_block, M_BODY)
    parent_keep_transform(gas_block, parent)
    meshes.append(gas_block)

    handguard = create_box(
        f"{spec.name}_Handguard",
        Vector((0.08, 0.22, 0.06)),
        base + Vector((0.0, -0.58, 0.0)),
    )
    assign_material(handguard, M_TEAM_TRIM)
    parent_keep_transform(handguard, parent)
    meshes.append(handguard)

    receiver = create_box(
        f"{spec.name}_Receiver",
        Vector((0.1, 0.18, 0.1)),
        base + Vector((0.0, -0.72, 0.0)),
    )
    assign_material(receiver, M_BODY)
    parent_keep_transform(receiver, parent)
    meshes.append(receiver)

    feed_cover = create_box(
        f"{spec.name}_FeedCover",
        Vector((0.08, 0.12, 0.04)),
        base + Vector((0.0, -0.68, 0.06)),
    )
    assign_material(feed_cover, M_BODY)
    parent_keep_transform(feed_cover, parent)
    meshes.append(feed_cover)

    mount = create_box(
        f"{spec.name}_Mount",
        Vector((0.14, 0.1, 0.12)),
        base + Vector((0.0, -0.78, -0.02)),
    )
    assign_material(mount, M_BODY)
    parent_keep_transform(mount, parent)
    meshes.append(mount)

    return PartResult(root=flash_hider, meshes=meshes)
