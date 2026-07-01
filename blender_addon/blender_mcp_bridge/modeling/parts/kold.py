from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Euler, Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_KOLD_GOLD, M_ROCK, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_icosphere
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class GoldMoteSpec:
    name: str
    location: Vector
    radius: float = 0.07
    scale: Vector = Vector((1.0, 1.0, 0.42))
    rotation: Vector = Vector((0.0, 0.0, 0.0))
    subdivisions: int = 1
    use_rock: bool = False


def create_gold_mote(spec: GoldMoteSpec, parent: bpy.types.Object) -> PartResult:
    """Low-profile gold/copper nugget sitting on the ground."""
    z = spec.radius * spec.scale.z
    location = Vector((spec.location.x, spec.location.y, z))

    mote = create_icosphere(
        spec.name,
        spec.radius,
        location,
        subdivisions=spec.subdivisions,
        scale=spec.scale,
    )
    mote.rotation_euler = Euler(
        (spec.rotation.x, spec.rotation.y, spec.rotation.z),
        "XYZ",
    )
    assign_material(mote, M_ROCK if spec.use_rock else M_KOLD_GOLD)
    parent_keep_transform(mote, parent)
    return PartResult(root=mote, meshes=[mote])


@dataclass
class KoldDepositClusterSpec:
    name: str = "KoldDeposit"


# Hand-authored scatter: wide but very low so harvesters stay visible.
KOLD_MOTE_LAYOUT: tuple[GoldMoteSpec, ...] = (
    GoldMoteSpec("KoldDeposit_Mote_01", Vector((0.0, 0.0, 0.0)), radius=0.1, scale=Vector((1.1, 0.95, 0.38))),
    GoldMoteSpec("KoldDeposit_Mote_02", Vector((0.42, 0.18, 0.0)), radius=0.075, rotation=Vector((0.15, 0.4, 0.9))),
    GoldMoteSpec("KoldDeposit_Mote_03", Vector((-0.35, 0.28, 0.0)), radius=0.068, scale=Vector((1.25, 0.8, 0.35))),
    GoldMoteSpec("KoldDeposit_Mote_04", Vector((0.22, -0.46, 0.0)), radius=0.082, rotation=Vector((-0.2, 1.1, 0.2))),
    GoldMoteSpec("KoldDeposit_Mote_05", Vector((-0.55, -0.12, 0.0)), radius=0.06, scale=Vector((0.9, 1.15, 0.4))),
    GoldMoteSpec("KoldDeposit_Mote_06", Vector((0.68, -0.22, 0.0)), radius=0.055, rotation=Vector((0.05, 0.7, 1.4))),
    GoldMoteSpec("KoldDeposit_Mote_07", Vector((-0.18, -0.58, 0.0)), radius=0.07, scale=Vector((1.05, 1.05, 0.32))),
    GoldMoteSpec("KoldDeposit_Mote_08", Vector((0.58, 0.52, 0.0)), radius=0.062, rotation=Vector((0.25, 2.0, 0.5))),
    GoldMoteSpec("KoldDeposit_Mote_09", Vector((-0.62, 0.44, 0.0)), radius=0.058, scale=Vector((1.2, 0.75, 0.36))),
    GoldMoteSpec("KoldDeposit_Mote_10", Vector((0.05, 0.72, 0.0)), radius=0.05, rotation=Vector((-0.1, 0.3, 2.2))),
    GoldMoteSpec("KoldDeposit_Mote_11", Vector((-0.08, -0.82, 0.0)), radius=0.054, scale=Vector((0.85, 1.2, 0.38))),
    GoldMoteSpec("KoldDeposit_Mote_12", Vector((0.82, 0.08, 0.0)), radius=0.048, rotation=Vector((0.12, 1.6, 0.15))),
    GoldMoteSpec("KoldDeposit_Mote_13", Vector((-0.78, -0.38, 0.0)), radius=0.052, scale=Vector((1.1, 0.9, 0.34))),
    GoldMoteSpec("KoldDeposit_Mote_14", Vector((0.38, -0.74, 0.0)), radius=0.046, rotation=Vector((0.08, 2.4, 0.65))),
    GoldMoteSpec("KoldDeposit_Mote_15", Vector((-0.42, 0.78, 0.0)), radius=0.044, scale=Vector((0.95, 1.05, 0.33))),
    GoldMoteSpec(
        "KoldDeposit_Mote_16",
        Vector((0.92, -0.48, 0.0)),
        radius=0.04,
        scale=Vector((1.0, 1.0, 0.3)),
        use_rock=True,
    ),
    GoldMoteSpec(
        "KoldDeposit_Mote_17",
        Vector((-0.9, 0.12, 0.0)),
        radius=0.038,
        scale=Vector((1.15, 0.85, 0.32)),
        use_rock=True,
    ),
)


def create_kold_deposit_cluster(spec: KoldDepositClusterSpec, parent: bpy.types.Object) -> PartResult:
    meshes: list[bpy.types.Object] = []
    for mote_spec in KOLD_MOTE_LAYOUT:
        result = create_gold_mote(mote_spec, parent)
        meshes.extend(result.meshes)
    return PartResult(root=meshes[0] if meshes else parent, meshes=meshes)
