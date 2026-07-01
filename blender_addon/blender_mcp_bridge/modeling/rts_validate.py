from __future__ import annotations

from typing import Any

import bpy
from mathutils import Vector

from blender_mcp_bridge.config import load_bridge_config
from blender_mcp_bridge.modeling.design.summit_vehicle import BOBCAT_ANIMATED_PIVOTS
from blender_mcp_bridge.modeling.design.summit_robot import SERVO_MK0_ANIMATED_PIVOTS
from blender_mcp_bridge.modeling.design.summit_gentes import GENTES_CYBORG_ANIMATED_PIVOTS
from blender_mcp_bridge.modeling.design.summit_gather_drone import GATHER_DRONE_ANIMATED_PIVOTS
from blender_mcp_bridge.modeling.design.summit_gentes_scavenger import SCAVENGER_ANIMATED_PIVOTS
from blender_mcp_bridge.modeling.design.summit_zenox_ze import ZE_ANIMATED_PIVOTS


def _mesh_world_bounds(obj: bpy.types.Object) -> tuple[Vector, Vector]:
    corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    mins = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
    maxs = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
    return mins, maxs


def _asset_mesh_bounds(root_name: str) -> tuple[Vector, Vector] | None:
    root = bpy.data.objects.get(root_name)
    if root is None:
        return None

    mesh_names = {root.name}
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        parent = obj
        while parent is not None:
            if parent.name == root_name or parent.name.startswith(f"{root_name}_"):
                mesh_names.add(obj.name)
                break
            parent = parent.parent

    mins: Vector | None = None
    maxs: Vector | None = None
    for obj in bpy.data.objects:
        if obj.name not in mesh_names or obj.type != "MESH":
            continue
        obj_mins, obj_maxs = _mesh_world_bounds(obj)
        mins = obj_mins if mins is None else Vector((min(mins.x, obj_mins.x), min(mins.y, obj_mins.y), min(mins.z, obj_mins.z)))
        maxs = obj_maxs if maxs is None else Vector((max(maxs.x, obj_maxs.x), max(maxs.y, obj_maxs.y), max(maxs.z, obj_maxs.z)))

    if mins is None or maxs is None:
        return _mesh_world_bounds(root)
    return mins, maxs


def _conventions() -> dict[str, Any]:
    config = load_bridge_config()
    return config.get("summit_conventions", {})


def validate_rts_asset(
    root_name: str,
    asset_kind: str = "vehicle",
    reference_object: str | None = None,
) -> dict:
    """Validate Summit RTS conventions for a procedural or hand-made asset."""
    conv = _conventions()
    issues: list[str] = []
    warnings: list[str] = []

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
            "asset_kind": asset_kind,
            "issues": [f"Root object '{root_name}' not found"],
            "warnings": [],
            "metrics": {},
        }

    tri_budget = int(
        conv.get("infantry_tri_budget", 1800)
        if asset_kind == "infantry"
        else conv.get("prop_tri_budget", 800)
        if asset_kind == "prop"
        else conv.get("building_tri_budget", 3500)
        if asset_kind == "building"
        else conv.get("vehicle_tri_budget", 2500)
    )
    tri_count = sum(
        max(0, len(poly.vertices) - 2)
        for obj in bpy.data.objects
        if obj.type == "MESH" and obj.data
        for poly in obj.data.polygons
    )
    if tri_count > tri_budget:
        issues.append(f"Triangle count {tri_count} exceeds budget {tri_budget}")

    body_mat = conv.get("material_body", "M_Body")
    trim_mat = conv.get("material_team_trim", "M_TeamTrim")
    led_mat = conv.get("material_team_led", "M_TeamLED")
    gold_mat = conv.get("material_kold_gold", "M_KoldGold")
    rock_mat = conv.get("material_rock", "M_Rock")
    mesh_objects = [obj for obj in bpy.data.objects if obj.type == "MESH"]
    if not mesh_objects:
        issues.append("No mesh objects in scene")

    has_body = any(
        body_mat in {slot.name for slot in (obj.data.materials or []) if slot}
        for obj in mesh_objects
    )
    has_trim = any(
        trim_mat in {slot.name for slot in (obj.data.materials or []) if slot}
        for obj in mesh_objects
    )
    has_led = any(
        led_mat in {slot.name for slot in (obj.data.materials or []) if slot}
        for obj in mesh_objects
    )
    has_gold = any(
        gold_mat in {slot.name for slot in (obj.data.materials or []) if slot}
        for obj in mesh_objects
    )
    has_rock = any(
        rock_mat in {slot.name for slot in (obj.data.materials or []) if slot}
        for obj in mesh_objects
    )
    if root_name == "GentesScavenger":
        from blender_mcp_bridge.modeling.materials import GENTES_WEATHERED_BODY_MATERIALS, M_GENTES_TRIM

        has_body = any(
            any(
                weathered_mat in {slot.name for slot in (obj.data.materials or []) if slot}
                for weathered_mat in GENTES_WEATHERED_BODY_MATERIALS
            )
            for obj in mesh_objects
        )
        has_trim = any(
            team_mat in {slot.name for slot in (obj.data.materials or []) if slot}
            for obj in mesh_objects
            for team_mat in (trim_mat, M_GENTES_TRIM)
        )
    if root_name == "ZenoxZe":
        from blender_mcp_bridge.modeling.materials import M_ZENOX_FLESH

        has_body = any(
            mat in {slot.name for slot in (obj.data.materials or []) if slot}
            for obj in mesh_objects
            for mat in (body_mat, M_ZENOX_FLESH)
        )
    if asset_kind == "prop":
        if not has_gold:
            issues.append(f"No mesh uses material '{gold_mat}'")
    else:
        if not has_body:
            issues.append(f"No mesh uses material '{body_mat}'")
        if not has_trim and not has_led:
            warnings.append(f"No mesh uses '{trim_mat}' or '{led_mat}' (team tint may not apply)")

    mins, maxs = _asset_mesh_bounds(root_name) or _mesh_world_bounds(root)
    length_y = maxs.y - mins.y
    width_x = maxs.x - mins.x
    height_z = maxs.z - mins.z
    pivot_tol = float(conv.get("ground_pivot_tolerance_m", 0.05))
    if root_name == "ZenoxZe":
        pivot_tol = 0.42
    if abs(mins.z) > pivot_tol:
        issues.append(f"Root bounds min Z={mins.z:.3f}m; pivot should sit on ground (Z≈0)")

    if asset_kind == "vehicle":
        min_len = float(conv.get("vehicle_min_length_m", 3.5))
        max_len = float(conv.get("vehicle_max_length_m", 6.0))
        if length_y < min_len or length_y > max_len:
            warnings.append(f"Vehicle length {length_y:.2f}m outside typical {min_len}-{max_len}m")
        forward_ratio = length_y / max(width_x, 0.01)
        if forward_ratio < 1.1:
            warnings.append(f"Forward (+Y) may be unclear; length/width ratio {forward_ratio:.2f}")

    if asset_kind == "building":
        target_footprint = float(conv.get("building_footprint_m", 3.0))
        footprint = max(length_y, width_x)
        if abs(footprint - target_footprint) > 0.45:
            warnings.append(
                f"Building footprint {footprint:.2f}m differs from typical {target_footprint}m tile grid"
            )
        if height_z > float(conv.get("building_max_height_m", 3.5)):
            warnings.append(f"Building height {height_z:.2f}m exceeds typical max")

    if asset_kind == "prop":
        max_height = float(conv.get("prop_max_height_m", 0.45))
        max_footprint = float(conv.get("prop_footprint_m", 2.8))
        if height_z > max_height:
            issues.append(f"Prop height {height_z:.2f}m exceeds max {max_height}m (should stay low on ground)")
        footprint = max(length_y, width_x)
        if footprint > max_footprint:
            warnings.append(f"Prop footprint {footprint:.2f}m exceeds typical {max_footprint}m")
        if not has_rock and not has_gold:
            pass

    if root_name == "Bobcat":
        for pivot_name in BOBCAT_ANIMATED_PIVOTS:
            if bpy.data.objects.get(pivot_name) is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "ServoMk0":
        for pivot_name in SERVO_MK0_ANIMATED_PIVOTS:
            if bpy.data.objects.get(pivot_name) is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "GentesCyborg":
        for pivot_name in GENTES_CYBORG_ANIMATED_PIVOTS:
            if bpy.data.objects.get(pivot_name) is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "GatherDrone":
        for pivot_name in GATHER_DRONE_ANIMATED_PIVOTS:
            if bpy.data.objects.get(pivot_name) is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "GentesScavenger":
        for pivot_name in SCAVENGER_ANIMATED_PIVOTS:
            if bpy.data.objects.get(pivot_name) is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "ZenoxZe":
        for pivot_name in ZE_ANIMATED_PIVOTS:
            if bpy.data.objects.get(pivot_name) is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "HumanOperationsCenter":
        from blender_mcp_bridge.modeling.design.summit_human_building import OPERATIONS_CENTER_ANIMATED_PIVOTS

        for pivot_name in OPERATIONS_CENTER_ANIMATED_PIVOTS:
            if bpy.data.objects.get(pivot_name) is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")

    if root_name == "JaguarAFV":
        from blender_mcp_bridge.modeling.design.summit_jaguar_afv import (
            JAGUAR_AFV_ANIMATED_PIVOTS,
            JAGUAR_AFV_CANNON_PIVOT,
            JAGUAR_AFV_COAX_PIVOT,
            JAGUAR_AFV_TURRET_PIVOT,
        )

        for pivot_name in JAGUAR_AFV_ANIMATED_PIVOTS:
            if bpy.data.objects.get(pivot_name) is None:
                issues.append(f"Missing animated pivot '{pivot_name}'")
        for pivot_name in (JAGUAR_AFV_TURRET_PIVOT, JAGUAR_AFV_CANNON_PIVOT, JAGUAR_AFV_COAX_PIVOT):
            if bpy.data.objects.get(pivot_name) is None:
                issues.append(f"Missing combat pivot '{pivot_name}'")

    if asset_kind == "infantry":
        target_h = float(conv.get("unit_height_m", 1.6))
        if height_z < target_h - 0.45 or height_z > target_h + 0.45:
            warnings.append(f"Infantry height {height_z:.2f}m outside target ~{target_h}m")

    scale_ok = True
    scale_metrics: dict[str, Any] = {}
    if reference_object:
        ref = bpy.data.objects.get(reference_object)
        if ref is None:
            warnings.append(f"Reference object '{reference_object}' not found")
        else:
            ref_mins, ref_maxs = _mesh_world_bounds(ref)
            ref_height = ref_maxs.z - ref_mins.z
            target = float(conv.get("unit_height_m", 1.6))
            delta = abs(ref_height - target)
            scale_ok = delta <= 0.35
            scale_metrics = {
                "reference_object": reference_object,
                "reference_height_m": round(ref_height, 3),
                "target_height_m": target,
                "delta_m": round(delta, 3),
            }
            if not scale_ok:
                warnings.append(f"Reference height differs from infantry target by {delta:.2f}m")

    required_anims = (
        []
        if asset_kind == "prop"
        else (
            ["idle"]
            if asset_kind == "building"
            else (
            ["idle", "walk", "attack"]
            if asset_kind == "infantry"
            else conv.get("vehicle_animation_names", ["idle", "harvest"])
            )
        )
    )
    missing_anims = [name for name in required_anims if bpy.data.actions.get(name) is None]
    if missing_anims:
        warnings.append(f"Missing actions: {', '.join(missing_anims)}")

    ok = len(issues) == 0
    scene.frame_set(previous_frame)
    return {
        "ok": ok,
        "root_name": root_name,
        "asset_kind": asset_kind,
        "issues": issues,
        "warnings": warnings,
        "metrics": {
            "tri_count": tri_count,
            "tri_budget": tri_budget,
            "length_m": round(length_y, 3),
            "width_m": round(width_x, 3),
            "height_m": round(height_z, 3),
            "min_z_m": round(mins.z, 3),
            "has_body_material": has_body,
            "has_team_trim_material": has_trim,
            "has_kold_gold_material": has_gold,
            "has_rock_material": has_rock,
            "scale_check": scale_metrics or None,
        },
        "message": "Asset passes Summit RTS validation."
        if ok
        else "Asset has validation issues — see 'issues' list.",
    }
