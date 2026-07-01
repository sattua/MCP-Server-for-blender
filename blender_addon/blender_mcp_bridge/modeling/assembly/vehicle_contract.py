from __future__ import annotations

import bpy
from mathutils import Vector


def create_root_empty(name: str) -> bpy.types.Object:
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.empty_display_type = "PLAIN_AXES"
    root.location = Vector((0.0, 0.0, 0.0))
    return root


def create_pivot_empty(name: str, location: Vector, parent: bpy.types.Object) -> bpy.types.Object:
    pivot = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(pivot)
    pivot.empty_display_type = "SPHERE"
    pivot.empty_display_size = 0.12
    pivot.location = location
    parent_keep_transform(pivot, parent)
    return pivot


def parent_keep_transform(child: bpy.types.Object, parent: bpy.types.Object) -> None:
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()


def mesh_world_min_z(root: bpy.types.Object) -> float:
    min_z = 0.0
    found = False
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        parent = obj
        while parent is not None:
            if parent.name == root.name:
                corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
                z = min(corner.z for corner in corners)
                min_z = z if not found else min(min_z, z)
                found = True
                break
            parent = parent.parent
    return min_z if found else 0.0


def ground_align_root(root: bpy.types.Object) -> float:
    bpy.context.view_layer.update()
    min_z = mesh_world_min_z(root)
    if min_z >= -1e-4:
        return 0.0
    root.location.z -= min_z
    bpy.context.view_layer.update()
    return -min_z


def count_asset_tris(root_name: str) -> int:
    total = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.data is None:
            continue
        parent = obj
        matched = False
        while parent is not None:
            if parent.name == root_name or parent.name.startswith(f"{root_name}_"):
                matched = True
                break
            parent = parent.parent
        if not matched:
            continue
        for poly in obj.data.polygons:
            total += max(0, len(poly.vertices) - 2)
    return total
