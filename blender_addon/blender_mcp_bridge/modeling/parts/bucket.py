from __future__ import annotations

from dataclasses import dataclass

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.assembly.vehicle_contract import parent_keep_transform
from blender_mcp_bridge.modeling.materials import M_BODY, assign_material
from blender_mcp_bridge.modeling.mesh_utils import create_bucket_scoop
from blender_mcp_bridge.modeling.types import PartResult


@dataclass
class BucketSpec:
    name: str = "Bobcat_Bucket"
    width: float = 1.85
    depth: float = 0.72
    height: float = 0.42
    lip_height: float = 0.28
    location: Vector = Vector((0.0, 0.0, 0.0))
    material: str = M_BODY


def create_bucket(spec: BucketSpec, parent: bpy.types.Object) -> PartResult:
    scoop = create_bucket_scoop(
        f"{spec.name}_Scoop",
        spec.width,
        spec.depth,
        spec.height,
        spec.lip_height,
        spec.location,
    )
    assign_material(scoop, spec.material)
    parent_keep_transform(scoop, parent)
    return PartResult(root=scoop, meshes=[scoop])
