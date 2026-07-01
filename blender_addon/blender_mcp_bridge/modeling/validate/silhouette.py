from __future__ import annotations

from typing import Any

import bpy
from mathutils import Vector

from blender_mcp_bridge.modeling.design.summit_vehicle import BOBCAT_ANIMATED_PIVOTS, BOBCAT_SILHOUETTE_PARTS
from blender_mcp_bridge.modeling.rts_validate import _asset_mesh_bounds, _conventions


def _find_parts_by_tokens(root_name: str, tokens: tuple[str, ...]) -> list[str]:
    found: list[str] = []
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        if not any(token in obj.name for token in tokens):
            continue
        parent = obj
        while parent is not None:
            if parent.name == root_name:
                found.append(obj.name)
                break
            parent = parent.parent
    return found


def validate_rts_silhouette(
    root_name: str,
    asset_kind: str = "vehicle",
) -> dict:
    """Heuristic RTS silhouette checks (top-down readability)."""
    conv = _conventions()
    issues: list[str] = []
    warnings: list[str] = []
    checklist: dict[str, Any] = {}

    scene = bpy.context.scene
    previous_frame = scene.frame_current
    scene.frame_set(1)
    bpy.context.view_layer.update()

    root = bpy.data.objects.get(root_name)
    if root is None:
        scene.frame_set(previous_frame)
        return {
            "ok": False,
            "root_name": root_name,
            "issues": [f"Root '{root_name}' not found"],
            "warnings": [],
            "checklist": {},
        }

    mins, maxs = _asset_mesh_bounds(root_name) or (Vector(), Vector())
    length_y = maxs.y - mins.y
    width_x = maxs.x - mins.x
    forward_ratio = length_y / max(width_x, 0.01)
    if asset_kind == "prop":
        checklist["forward_evident"] = True
        from blender_mcp_bridge.modeling.design.summit_prop import KOLD_SILHOUETTE_TOKENS

        motes = _find_parts_by_tokens(root_name, KOLD_SILHOUETTE_TOKENS)
        checklist["has_motes"] = len(motes) >= 8
        if len(motes) < 8:
            issues.append(f"Expected at least 8 gold motes, found {len(motes)}")
    elif root_name == "GatherDrone":
        checklist["forward_evident"] = True
    elif root_name == "ZenoxZe":
        checklist["forward_evident"] = True
    elif asset_kind == "building":
        checklist["forward_evident"] = True
    else:
        checklist["forward_evident"] = forward_ratio >= 1.15
        if forward_ratio < 1.15:
            issues.append(
                f"Forward axis unclear: length/width ratio {forward_ratio:.2f} (want >= 1.15 for +Y forward)"
            )

    if asset_kind in {"vehicle", "infantry"}:
        part_map = BOBCAT_SILHOUETTE_PARTS if root_name == "Bobcat" else {
            "cab": ("Cab", "Cabin"),
            "wheels": ("Wheel",),
            "arms": ("Arm",),
            "bucket": ("Bucket",),
        }
        if root_name == "ServoMk0":
            from blender_mcp_bridge.modeling.design.summit_robot import SERVO_MK0_SILHOUETTE_PARTS

            part_map = SERVO_MK0_SILHOUETTE_PARTS
        if root_name == "GentesCyborg":
            from blender_mcp_bridge.modeling.design.summit_gentes import GENTES_CYBORG_SILHOUETTE_PARTS

            part_map = GENTES_CYBORG_SILHOUETTE_PARTS
        if root_name == "GatherDrone":
            from blender_mcp_bridge.modeling.design.summit_gather_drone import GATHER_DRONE_SILHOUETTE_PARTS

            part_map = GATHER_DRONE_SILHOUETTE_PARTS
        if root_name == "GentesScavenger":
            from blender_mcp_bridge.modeling.design.summit_gentes_scavenger import SCAVENGER_SILHOUETTE_PARTS

            part_map = SCAVENGER_SILHOUETTE_PARTS
        if root_name == "ZenoxZe":
            from blender_mcp_bridge.modeling.design.summit_zenox_ze import ZE_SILHOUETTE_PARTS

            part_map = ZE_SILHOUETTE_PARTS
        if root_name == "JaguarAFV":
            from blender_mcp_bridge.modeling.design.summit_jaguar_afv import JAGUAR_AFV_SILHOUETTE_PARTS

            part_map = JAGUAR_AFV_SILHOUETTE_PARTS
        for part_key, tokens in part_map.items():
            matches = _find_parts_by_tokens(root_name, tokens)
            checklist[f"has_{part_key}"] = len(matches) > 0
            if not matches:
                issues.append(f"Missing silhouette part '{part_key}' (tokens: {', '.join(tokens)})")
            elif part_key == "wheels" and root_name == "JaguarAFV" and len(matches) < 6:
                warnings.append(f"Expected 6 road wheels, found {len(matches)} mesh(es)")
            elif part_key == "wheels" and root_name != "JaguarAFV" and len(matches) < 4:
                warnings.append(f"Expected 4 wheels, found {len(matches)} mesh(es)")
            elif part_key == "legs" and len(matches) < 2:
                warnings.append(f"Expected 2 legs, found {len(matches)} mesh(es)")

    if asset_kind == "building":
        from blender_mcp_bridge.modeling.design.summit_human_building import OPERATIONS_CENTER_SILHOUETTE_PARTS

        part_map = OPERATIONS_CENTER_SILHOUETTE_PARTS if root_name == "HumanOperationsCenter" else {
            "base": ("Slab", "Base"),
        }
        for part_key, tokens in part_map.items():
            matches = _find_parts_by_tokens(root_name, tokens)
            checklist[f"has_{part_key}"] = len(matches) > 0
            if not matches:
                issues.append(f"Missing silhouette part '{part_key}' (tokens: {', '.join(tokens)})")
            elif part_key == "vents" and len(matches) < 2:
                warnings.append(f"Expected 2 roof vents, found {len(matches)} mesh(es)")

    for pivot_name in BOBCAT_ANIMATED_PIVOTS if root_name == "Bobcat" else ():
        pivot = bpy.data.objects.get(pivot_name)
        checklist[f"pivot_{pivot_name}"] = pivot is not None
        if pivot is None:
            issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "ServoMk0":
        from blender_mcp_bridge.modeling.design.summit_robot import SERVO_MK0_ANIMATED_PIVOTS

        for pivot_name in SERVO_MK0_ANIMATED_PIVOTS:
            pivot = bpy.data.objects.get(pivot_name)
            checklist[f"pivot_{pivot_name}"] = pivot is not None
            if pivot is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "GentesCyborg":
        from blender_mcp_bridge.modeling.design.summit_gentes import GENTES_CYBORG_ANIMATED_PIVOTS

        for pivot_name in GENTES_CYBORG_ANIMATED_PIVOTS:
            pivot = bpy.data.objects.get(pivot_name)
            checklist[f"pivot_{pivot_name}"] = pivot is not None
            if pivot is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "GatherDrone":
        from blender_mcp_bridge.modeling.design.summit_gather_drone import GATHER_DRONE_ANIMATED_PIVOTS

        for pivot_name in GATHER_DRONE_ANIMATED_PIVOTS:
            pivot = bpy.data.objects.get(pivot_name)
            checklist[f"pivot_{pivot_name}"] = pivot is not None
            if pivot is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "GentesScavenger":
        from blender_mcp_bridge.modeling.design.summit_gentes_scavenger import SCAVENGER_ANIMATED_PIVOTS

        for pivot_name in SCAVENGER_ANIMATED_PIVOTS:
            pivot = bpy.data.objects.get(pivot_name)
            checklist[f"pivot_{pivot_name}"] = pivot is not None
            if pivot is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "ZenoxZe":
        from blender_mcp_bridge.modeling.design.summit_zenox_ze import ZE_ANIMATED_PIVOTS

        for pivot_name in ZE_ANIMATED_PIVOTS:
            pivot = bpy.data.objects.get(pivot_name)
            checklist[f"pivot_{pivot_name}"] = pivot is not None
            if pivot is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "HumanOperationsCenter":
        from blender_mcp_bridge.modeling.design.summit_human_building import OPERATIONS_CENTER_ANIMATED_PIVOTS

        for pivot_name in OPERATIONS_CENTER_ANIMATED_PIVOTS:
            pivot = bpy.data.objects.get(pivot_name)
            checklist[f"pivot_{pivot_name}"] = pivot is not None
            if pivot is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    mesh_objects = [
        obj
        for obj in bpy.data.objects
        if obj.type == "MESH" and obj.parent is not None
    ]
    unapplied = []
    for obj in mesh_objects:
        parent = obj
        under_root = False
        while parent is not None:
            if parent.name == root_name:
                under_root = True
                break
            parent = parent.parent
        if not under_root:
            continue
        scale = obj.scale
        if abs(scale.x - 1.0) > 0.01 or abs(scale.y - 1.0) > 0.01 or abs(scale.z - 1.0) > 0.01:
            unapplied.append(obj.name)
    checklist["transforms_clean"] = len(unapplied) == 0
    if unapplied:
        warnings.append(
            f"Meshes with non-unit scale (apply before export): {', '.join(unapplied[:6])}"
        )

    checklist["readable_from_rts"] = len(issues) == 0
    scene.frame_set(previous_frame)

    ok = len(issues) == 0
    return {
        "ok": ok,
        "root_name": root_name,
        "asset_kind": asset_kind,
        "issues": issues,
        "warnings": warnings,
        "checklist": checklist,
        "metrics": {
            "length_m": round(length_y, 3),
            "width_m": round(width_x, 3),
            "forward_ratio": round(forward_ratio, 3),
        },
        "message": "Silhouette passes RTS readability checks."
        if ok
        else "Silhouette has readability issues — see checklist.",
    }


def render_rts_silhouette_preview(
    root_name: str,
    output_path: str,
    camera_height_m: float = 35.0,
    resolution: int = 512,
) -> dict:
    """Render an orthographic top-down preview for RTS silhouette review."""
    from pathlib import Path

    path = Path(output_path).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)

    root = bpy.data.objects.get(root_name)
    if root is None:
        raise ValueError(f"Root '{root_name}' not found")

    scene = bpy.context.scene
    previous_frame = scene.frame_current
    scene.frame_set(1)
    bpy.context.view_layer.update()

    mins, maxs = _asset_mesh_bounds(root_name) or (Vector((-1, -1, 0)), Vector((1, 1, 1)))
    center = (mins + maxs) * 0.5
    span = max(maxs.x - mins.x, maxs.y - mins.y, 2.0)

    cam_data = bpy.data.cameras.new("RTS_Silhouette_Cam")
    cam_obj = bpy.data.objects.new("RTS_Silhouette_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = span * 1.35
    cam_obj.location = center + Vector((0.0, 0.0, camera_height_m))
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)

    previous_camera = scene.camera
    scene.camera = cam_obj
    scene.render.resolution_x = resolution
    scene.render.resolution_y = resolution
    scene.render.filepath = str(path)
    scene.render.image_settings.file_format = "PNG"

    bpy.ops.render.render(write_still=True)
    ortho_scale = cam_data.ortho_scale

    scene.camera = previous_camera
    scene.frame_set(previous_frame)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)

    return {
        "output_path": str(path),
        "camera_height_m": camera_height_m,
        "ortho_scale": round(ortho_scale, 3),
        "center": [round(center.x, 3), round(center.y, 3), round(center.z, 3)],
    }
