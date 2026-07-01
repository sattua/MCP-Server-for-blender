from __future__ import annotations

import bmesh
import bpy
from mathutils import Matrix, Vector


def _link_object(obj: bpy.types.Object, collection: bpy.types.Collection) -> None:
    if obj.name not in collection.objects:
        collection.objects.link(obj)


def _finalize_mesh(name: str, bm: bmesh.types.BMesh, location: Vector) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    _link_object(obj, bpy.context.scene.collection)
    return obj


def create_box(name: str, size: Vector, location: Vector) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((size.x, size.y, size.z)), verts=bm.verts)
    return _finalize_mesh(name, bm, location)


def create_cylinder(
    name: str,
    radius: float,
    depth: float,
    location: Vector,
    segments: int = 8,
    axis: str = "Z",
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=max(3, segments),
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    if axis == "X":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(1.5708, 3, "Y"))
    elif axis == "Y":
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(1.5708, 3, "X"))
    return _finalize_mesh(name, bm, location)


def create_bucket_scoop(
    name: str,
    width: float,
    depth: float,
    height: float,
    lip_height: float,
    location: Vector,
) -> bpy.types.Object:
    """Wide industrial scoop: floor + front lip + side walls."""
    hw = width * 0.5
    hd = depth * 0.5
    verts = [
        (-hw, -hd, 0.0),
        (hw, -hd, 0.0),
        (hw, hd, 0.0),
        (-hw, hd, 0.0),
        (-hw * 0.92, hd + lip_height * 0.35, height * 0.55),
        (hw * 0.92, hd + lip_height * 0.35, height * 0.55),
        (-hw * 0.85, hd + lip_height, height),
        (hw * 0.85, hd + lip_height, height),
        (-hw, -hd, height * 0.25),
        (hw, -hd, height * 0.25),
    ]
    faces = [
        (0, 1, 2, 3),
        (3, 2, 6, 7),
        (2, 1, 5, 6),
        (1, 0, 8, 9),
        (0, 3, 7, 8),
        (5, 9, 8, 7),
        (5, 1, 9),
        (6, 5, 7),
        (4, 3, 7),
        (4, 6, 7),
        (4, 0, 3),
        (4, 8, 0),
    ]
    bm = bmesh.new()
    vert_map = [bm.verts.new(v) for v in verts]
    bm.verts.ensure_lookup_table()
    for face in faces:
        bm.faces.new([vert_map[i] for i in face])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finalize_mesh(name, bm, location)


def create_icosphere(
    name: str,
    radius: float,
    location: Vector,
    subdivisions: int = 1,
    scale: Vector | None = None,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_icosphere(
        bm,
        subdivisions=max(1, subdivisions),
        radius=radius,
    )
    if scale is not None:
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return _finalize_mesh(name, bm, location)


def count_scene_tris() -> int:
    total = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.data is None:
            continue
        for poly in obj.data.polygons:
            total += max(0, len(poly.vertices) - 2)
    return total


def delete_object_if_exists(name: str) -> None:
    obj = bpy.data.objects.get(name)
    if obj is None:
        return
    mesh = obj.data if obj.type == "MESH" else None
    bpy.data.objects.remove(obj, do_unlink=True)
    if mesh and mesh.users == 0:
        bpy.data.meshes.remove(mesh)


def clear_model_objects(prefix: str = "Bobcat") -> None:
    to_remove = [obj for obj in bpy.data.objects if obj.name.startswith(prefix)]
    for obj in to_remove:
        mesh = obj.data if obj.type == "MESH" else None
        bpy.data.objects.remove(obj, do_unlink=True)
        if mesh and mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for action_name in ("idle", "harvest", "walk", "attack"):
        action = bpy.data.actions.get(action_name)
        if action and action.users == 0:
            bpy.data.actions.remove(action)
