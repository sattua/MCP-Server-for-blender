from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from mcp_server.bridge_client import BridgeClient, BridgeError
from mcp_server.schemas import load_config

config = load_config()
bridge = BridgeClient(config)

mcp = FastMCP(
    "blender",
    instructions=(
        "Control Blender through a local bridge. bpy runs inside Blender — start the "
        "Blender MCP Bridge addon before calling tools. Inspect the scene before "
        "animating. Use in-place walk (no hip translation) for RTS exports."
    ),
)


def _run(command: str, **args: Any) -> str:
    try:
        data = bridge.execute(command, **args)
        return json.dumps(data, indent=2, ensure_ascii=False)
    except BridgeError as exc:
        payload: dict[str, Any] = {"ok": False, "error": str(exc)}
        if exc.hints:
            payload["hints"] = exc.hints
        return json.dumps(payload, indent=2, ensure_ascii=False)


# --- Connection / config ---


@mcp.tool()
def ping_blender() -> str:
    """Check that Blender bridge is running and responding."""
    return _run("ping")


@mcp.tool()
def get_server_config() -> str:
    """Return MCP server config (bridge URL, export targets, Summit conventions)."""
    return json.dumps(
        {
            "bridge_url": config.bridge_url,
            "export_targets": config.export_targets,
            "summit_conventions": config.summit_conventions,
        },
        indent=2,
    )


# --- Scene inspection (agent must not work blind) ---


@mcp.tool()
def scene_information() -> str:
    """Scene summary: file path, frame range, object/armature/action counts."""
    return _run("scene_information")


@mcp.tool()
def list_objects(filter_type: str = "ALL") -> str:
    """List objects. filter_type: ALL, MESH, ARMATURE, EMPTY, CURVE."""
    return _run("list_objects", filter_type=filter_type)


@mcp.tool()
def list_armatures() -> str:
    """List armature objects in the scene."""
    return _run("list_armatures")


@mcp.tool()
def list_bones(armature_name: str) -> str:
    """List bone names for an armature (pose or edit names)."""
    return _run("list_bones", armature_name=armature_name)


@mcp.tool()
def list_actions() -> str:
    """List all actions (animation clips) in the blend file."""
    return _run("list_actions")


@mcp.tool()
def get_object_transform(object_name: str) -> str:
    """Get location, rotation, and scale for an object."""
    return _run("get_object_transform", object_name=object_name)


# --- Animation (MVP) ---


@mcp.tool()
def create_action(name: str) -> str:
    """Create a new empty action (animation clip) with the given name."""
    return _run("create_action", name=name)


@mcp.tool()
def rename_action(old_name: str, new_name: str) -> str:
    """Rename an existing action."""
    return _run("rename_action", old_name=old_name, new_name=new_name)


@mcp.tool()
def set_active_action(armature_name: str, action_name: str) -> str:
    """Assign an action to an armature for editing/playback."""
    return _run("set_active_action", armature_name=armature_name, action_name=action_name)


@mcp.tool()
def set_frame(frame: int) -> str:
    """Set the current scene frame."""
    return _run("set_frame", frame=int(frame))


@mcp.tool()
def set_bone_rotation_keyframe(
    armature_name: str,
    bone_name: str,
    frame: int,
    rotation_euler: list[float],
    action_name: str | None = None,
) -> str:
    """Insert a rotation keyframe (Euler XYZ radians) on a pose bone."""
    return _run(
        "set_bone_rotation_keyframe",
        armature_name=armature_name,
        bone_name=bone_name,
        frame=int(frame),
        rotation_euler=rotation_euler,
        action_name=action_name,
    )


@mcp.tool()
def set_action_loop_mode(action_name: str, loop_mode: str = "REPEAT") -> str:
    """Set action cycle mode: REPEAT, CLAMP, or PING_PONG."""
    return _run("set_action_loop_mode", action_name=action_name, loop_mode=loop_mode)


# --- Export / validation ---


@mcp.tool()
def export_gltf(
    output_path: str,
    export_format: str = "GLB",
    action_names: list[str] | None = None,
    apply_transform: bool = True,
) -> str:
    """Export glTF/GLB. action_names limits exported animations (None = all)."""
    return _run(
        "export_gltf",
        output_path=output_path,
        export_format=export_format,
        action_names=action_names,
        apply_transform=apply_transform,
    )


@mcp.tool()
def export_to_summit(
    target_key: str,
    filename: str,
    export_format: str = "GLB",
    action_names: list[str] | None = None,
) -> str:
    """Export to a configured Summit folder (see config export_targets)."""
    return _run(
        "export_to_summit",
        target_key=target_key,
        filename=filename,
        export_format=export_format,
        action_names=action_names,
    )


@mcp.tool()
def validate_scene_scale(reference_object: str | None = None) -> str:
    """Validate unit scale: checks mesh height vs Summit infantry target (~1.6m)."""
    return _run("validate_scene_scale", reference_object=reference_object)


@mcp.tool()
def validate_action_root_motion(action_name: str, root_bone: str = "Hips") -> str:
    """Warn if root bone has location keyframes (bad for in-place RTS locomotion)."""
    return _run("validate_action_root_motion", action_name=action_name, root_bone=root_bone)


@mcp.tool()
def create_summit_bobcat(clear_existing: bool = True) -> str:
    """Build Bobcat V1 blockout (simple boxes, idle + harvest)."""
    return _run("create_summit_bobcat", clear_existing=clear_existing)


@mcp.tool()
def create_summit_bobcat_v2(clear_existing: bool = True) -> str:
    """Build Bobcat V2 from RTS parts catalog (chunky Generals-style, idle + harvest)."""
    return _run("create_summit_bobcat_v2", clear_existing=clear_existing)


@mcp.tool()
def create_summit_servo_mk0_v2(clear_existing: bool = True) -> str:
    """Build Servo Mk0 V2 biped (shield, gun, digitigrade legs, idle/walk/attack)."""
    return _run("create_summit_servo_mk0_v2", clear_existing=clear_existing)


@mcp.tool()
def create_summit_kold_deposit_v1(clear_existing: bool = True) -> str:
    """Build Kold deposit V1 — low gold motes scattered on the ground."""
    return _run("create_summit_kold_deposit_v1", clear_existing=clear_existing)


@mcp.tool()
def create_summit_gentes_cyborg_v1(clear_existing: bool = True) -> str:
    """Build Gentes Cyborg V1 — heavy infantry with minigun (idle/walk/attack)."""
    return _run("create_summit_gentes_cyborg_v1", clear_existing=clear_existing)


@mcp.tool()
def create_summit_gather_drone_v1(clear_existing: bool = True) -> str:
    """Build Robot Gather Drone V1 — square hover harvester with suction (idle/harvest)."""
    return _run("create_summit_gather_drone_v1", clear_existing=clear_existing)


@mcp.tool()
def create_summit_scavenger_v1(clear_existing: bool = True) -> str:
    """Build Gentes Scavenger V1 — pickup harvester with front loader bucket (idle/harvest)."""
    return _run("create_summit_scavenger_v1", clear_existing=clear_existing)


@mcp.tool()
def create_summit_zenox_ze_v1(clear_existing: bool = True) -> str:
    """Build Zenox Ze V1 — sperm-like harvester with many tails (idle/walk/harvest)."""
    return _run("create_summit_zenox_ze_v1", clear_existing=clear_existing)


@mcp.tool()
def create_summit_operations_center_v1(clear_existing: bool = True) -> str:
    """Build Human Operations Center V1 — NORAD-style HQ with roof whirlybirds (idle)."""
    return _run("create_summit_operations_center_v1", clear_existing=clear_existing)


@mcp.tool()
def create_summit_jaguar_afv_v1(clear_existing: bool = True) -> str:
    """Build Human Jaguar AFV V1 — tracked turret tank with cannon + coax trace pivots (idle/walk)."""
    return _run("create_summit_jaguar_afv_v1", clear_existing=clear_existing)


@mcp.tool()
def validate_rts_asset(
    root_name: str,
    asset_kind: str = "vehicle",
    reference_object: str | None = None,
) -> str:
    """Validate Summit RTS asset conventions (materials, tris, pivot, animations)."""
    return _run(
        "validate_rts_asset",
        root_name=root_name,
        asset_kind=asset_kind,
        reference_object=reference_object,
    )


@mcp.tool()
def validate_rts_silhouette(root_name: str, asset_kind: str = "vehicle") -> str:
    """RTS silhouette checks: forward axis, cab/wheels/arms/bucket, animated pivots."""
    return _run("validate_rts_silhouette", root_name=root_name, asset_kind=asset_kind)


@mcp.tool()
def render_rts_silhouette_preview(
    root_name: str,
    output_path: str,
    camera_height_m: float = 35.0,
    resolution: int = 512,
) -> str:
    """Orthographic top-down PNG for RTS silhouette review (~35m camera)."""
    return _run(
        "render_rts_silhouette_preview",
        root_name=root_name,
        output_path=output_path,
        camera_height_m=camera_height_m,
        resolution=int(resolution),
    )


@mcp.tool()
def render_preview(
    output_path: str,
    frame: int | None = None,
    resolution_x: int = 512,
    resolution_y: int = 512,
) -> str:
    """Render a still preview PNG from the active camera."""
    return _run(
        "render_preview",
        output_path=output_path,
        frame=frame,
        resolution_x=int(resolution_x),
        resolution_y=int(resolution_y),
    )


def run() -> None:
    mcp.run(transport="stdio")
