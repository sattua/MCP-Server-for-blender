from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import (
    M_GENTES_METAL,
    M_GENTES_PAINT,
    M_GENTES_RUBBER,
    M_GENTES_RUST,
    M_GENTES_SCRAP,
    M_GENTES_TRIM,
    M_GLASS_DARK,
    M_KOLD_GOLD,
    assign_material,
)
from blender_mcp_bridge.modeling.mesh_utils import create_box, create_cylinder
from blender_mcp_bridge.modeling.types import PartResult

M_GENTES_GLASS_DIRTY = f"{M_GLASS_DARK}_Dirty"


@dataclass
class PickupChassisSpec:
    name: str = "GentesScavenger_Chassis"
    width: float = 1.48
    length: float = 2.35
    height: float = 0.38
    location: Vector = Vector((0.0, -0.08, 0.0))


def create_pickup_chassis(spec: PickupChassisSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    frame = create_box(
        spec.name,
        Vector((spec.width, spec.length, spec.height)),
        spec.location + Vector((0.0, 0.0, spec.height * 0.5)),
    )
    assign_material(frame, M_GENTES_METAL)
    parent_keep_transform(frame, parent)
    meshes.append(frame)

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        rail = create_box(
            f"{spec.name}_Rail_{side}",
            Vector((0.1, spec.length * 0.88, 0.16)),
            spec.location + Vector((x_sign * (spec.width * 0.5 + 0.03), 0.02, spec.height * 0.85)),
        )
        assign_material(rail, M_GENTES_RUST)
        parent_keep_transform(rail, parent)
        meshes.append(rail)

    trim = create_box(
        "GentesScavenger_TeamTrim",
        Vector((spec.width + 0.04, spec.length * 0.55, 0.06)),
        spec.location + Vector((0.0, 0.15, spec.height + 0.01)),
    )
    assign_material(trim, M_GENTES_TRIM)
    parent_keep_transform(trim, parent)
    meshes.append(trim)

    return PartResult(root=frame, meshes=meshes)


@dataclass
class PickupCabSpec:
    name: str = "GentesScavenger_Cab"
    location: Vector = Vector((0.0, -0.82, 0.0))


def create_pickup_cab(spec: PickupCabSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    base = create_box(
        f"{spec.name}_Base",
        Vector((1.32, 0.72, 0.62)),
        spec.location + Vector((0.0, 0.0, 0.35)),
    )
    assign_material(base, M_GENTES_PAINT)
    parent_keep_transform(base, parent)
    meshes.append(base)

    roof = create_box(
        f"{spec.name}_Roof",
        Vector((1.22, 0.66, 0.18)),
        spec.location + Vector((0.0, -0.02, 0.72)),
    )
    roof.rotation_euler = Euler((-0.22, 0.0, 0.0), "XYZ")
    assign_material(roof, M_GENTES_PAINT)
    parent_keep_transform(roof, parent)
    meshes.append(roof)

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        window = create_box(
            f"{spec.name}_Window_{side}",
            Vector((0.06, 0.42, 0.28)),
            spec.location + Vector((x_sign * 0.62, 0.04, 0.42)),
        )
        assign_material(window, M_GENTES_GLASS_DIRTY)
        parent_keep_transform(window, parent)
        meshes.append(window)

        rust_streak = create_box(
            f"{spec.name}_Rust_{side}",
            Vector((0.08, 0.52, 0.14)),
            spec.location + Vector((x_sign * 0.64, -0.08, 0.18)),
        )
        assign_material(rust_streak, M_GENTES_RUST)
        parent_keep_transform(rust_streak, parent)
        meshes.append(rust_streak)

    fender_patch = create_box(
        f"{spec.name}_FenderRust",
        Vector((1.28, 0.12, 0.1)),
        spec.location + Vector((0.0, 0.34, 0.12)),
    )
    assign_material(fender_patch, M_GENTES_RUST)
    parent_keep_transform(fender_patch, parent)
    meshes.append(fender_patch)

    return PartResult(root=base, meshes=meshes)


@dataclass
class PickupBedSpec:
    name: str = "GentesScavenger_Bed"
    location: Vector = Vector((0.0, 0.38, 0.0))


def create_pickup_bed(spec: PickupBedSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    bed = create_box(
        spec.name,
        Vector((1.28, 0.95, 0.22)),
        spec.location + Vector((0.0, 0.0, 0.48)),
    )
    assign_material(bed, M_GENTES_METAL)
    parent_keep_transform(bed, parent)
    meshes.append(bed)

    wall_h = 0.18
    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        wall = create_box(
            f"{spec.name}_Wall_{side}",
            Vector((0.06, 0.88, wall_h)),
            spec.location + Vector((x_sign * 0.6, 0.0, 0.58)),
        )
        assign_material(wall, M_GENTES_PAINT)
        parent_keep_transform(wall, parent)
        meshes.append(wall)

        wall_rust = create_box(
            f"{spec.name}_WallRust_{side}",
            Vector((0.04, 0.22, 0.1)),
            spec.location + Vector((x_sign * 0.6, 0.28, 0.52)),
        )
        assign_material(wall_rust, M_GENTES_RUST)
        parent_keep_transform(wall_rust, parent)
        meshes.append(wall_rust)

    tailgate = create_box(
        f"{spec.name}_Tailgate",
        Vector((1.2, 0.06, wall_h)),
        spec.location + Vector((0.0, -0.48, 0.58)),
    )
    assign_material(tailgate, M_GENTES_RUST)
    parent_keep_transform(tailgate, parent)
    meshes.append(tailgate)

    scrap = create_box(
        "GentesScavenger_Scrap",
        Vector((0.9, 0.55, 0.16)),
        spec.location + Vector((0.0, 0.02, 0.62)),
    )
    assign_material(scrap, M_KOLD_GOLD)
    parent_keep_transform(scrap, parent)
    meshes.append(scrap)

    chunk_offsets = (
        (0.22, 0.18, 0.08),
        (-0.18, -0.12, 0.1),
        (0.05, -0.22, 0.12),
    )
    for index, (x, y, z) in enumerate(chunk_offsets):
        chunk = create_box(
            f"GentesScavenger_ScrapChunk_{index}",
            Vector((0.18, 0.14, 0.1)),
            spec.location + Vector((x, y, 0.58 + z)),
        )
        chunk.rotation_euler = Euler((0.1, 0.15, index * 0.4), "XYZ")
        assign_material(chunk, M_GENTES_SCRAP)
        parent_keep_transform(chunk, parent)
        meshes.append(chunk)

    return PartResult(root=bed, meshes=meshes)


@dataclass
class FrontBumperSpec:
    name: str = "GentesScavenger_Bumper"
    location: Vector = Vector((0.0, 1.05, 0.18))


def create_front_bumper(spec: FrontBumperSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    bumper = create_box(
        spec.name,
        Vector((1.38, 0.16, 0.28)),
        spec.location,
    )
    assign_material(bumper, M_GENTES_RUST)
    parent_keep_transform(bumper, parent)
    meshes.append(bumper)

    hitch = create_cylinder(
        f"{spec.name}_Hitch",
        0.05,
        0.22,
        spec.location + Vector((0.0, 0.12, -0.08)),
        segments=6,
        axis="Y",
    )
    assign_material(hitch, M_GENTES_METAL)
    parent_keep_transform(hitch, parent)
    meshes.append(hitch)

    for side, x_sign in (("L", -1.0), ("R", 1.0)):
        corner = create_box(
            f"{spec.name}_Corner_{side}",
            Vector((0.14, 0.1, 0.18)),
            spec.location + Vector((x_sign * 0.62, -0.02, -0.04)),
        )
        assign_material(corner, M_GENTES_RUST)
        parent_keep_transform(corner, parent)
        meshes.append(corner)

    return PartResult(root=bumper, meshes=meshes)


@dataclass
class RustExhaustSpec:
    name: str = "GentesScavenger_Exhaust"
    location: Vector = Vector((0.52, -0.42, 0.52))


def create_rust_exhaust(spec: RustExhaustSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []

    stack = create_cylinder(
        spec.name,
        0.06,
        0.38,
        spec.location,
        segments=6,
        axis="Z",
    )
    assign_material(stack, M_GENTES_RUST)
    parent_keep_transform(stack, parent)
    meshes.append(stack)

    tip = create_cylinder(
        f"{spec.name}_Tip",
        0.075,
        0.08,
        spec.location + Vector((0.0, 0.0, 0.22)),
        segments=6,
        axis="Z",
    )
    assign_material(tip, M_GENTES_METAL)
    parent_keep_transform(tip, parent)
    meshes.append(tip)

    soot = create_box(
        f"{spec.name}_Soot",
        Vector((0.1, 0.08, 0.06)),
        spec.location + Vector((0.0, 0.0, 0.28)),
    )
    assign_material(soot, M_GENTES_SCRAP)
    parent_keep_transform(soot, parent)
    meshes.append(soot)

    return PartResult(root=stack, meshes=meshes)


@dataclass
class LoaderArmSpec:
    name: str
    x_sign: float


def create_loader_arm(spec: LoaderArmSpec, pivot: bpy.types.Object) -> PartResult:
    """Compact front-loader arms for pickup bucket."""
    meshes: list[bpy.types.Object] = []

    joint = create_box(
        f"{spec.name}_Joint",
        Vector((0.18, 0.18, 0.2)),
        Vector((spec.x_sign * 0.04, 0.02, 0.04)),
    )
    assign_material(joint, M_GENTES_RUST)
    parent_keep_transform(joint, pivot)
    meshes.append(joint)

    upper = create_box(
        f"{spec.name}_Upper",
        Vector((0.14, 0.72, 0.16)),
        Vector((spec.x_sign * 0.06, 0.38, 0.02)),
    )
    upper.rotation_euler[0] = 0.18
    assign_material(upper, M_GENTES_METAL)
    parent_keep_transform(upper, pivot)
    meshes.append(upper)

    fore = create_box(
        f"{spec.name}_Fore",
        Vector((0.12, 0.62, 0.14)),
        Vector((spec.x_sign * 0.08, 0.82, -0.04)),
    )
    fore.rotation_euler[0] = -0.35
    assign_material(fore, M_GENTES_METAL)
    parent_keep_transform(fore, pivot)
    meshes.append(fore)

    grease = create_box(
        f"{spec.name}_Grease",
        Vector((0.08, 0.1, 0.08)),
        Vector((spec.x_sign * 0.1, 0.62, -0.02)),
    )
    assign_material(grease, M_GENTES_RUST)
    parent_keep_transform(grease, pivot)
    meshes.append(grease)

    return PartResult(root=joint, meshes=meshes)


def create_bucket_weathering(parent: bpy.types.Object, location: Vector) -> PartResult:
    """Rust lip and tooth wear on the loader bucket."""
    meshes: list[bpy.types.Object] = []

    lip = create_box(
        "GentesScavenger_Bucket_RustLip",
        Vector((1.08, 0.1, 0.08)),
        location + Vector((0.0, 0.52, 0.08)),
    )
    assign_material(lip, M_GENTES_RUST)
    parent_keep_transform(lip, parent)
    meshes.append(lip)

    for index, x in enumerate((-0.38, -0.12, 0.14, 0.38)):
        tooth = create_box(
            f"GentesScavenger_Bucket_Tooth_{index}",
            Vector((0.08, 0.06, 0.1)),
            location + Vector((x, 0.62, -0.02)),
        )
        tooth.rotation_euler[0] = 0.15
        assign_material(tooth, M_GENTES_SCRAP if index % 2 else M_GENTES_RUST)
        parent_keep_transform(tooth, parent)
        meshes.append(tooth)

    return PartResult(root=lip, meshes=meshes)
