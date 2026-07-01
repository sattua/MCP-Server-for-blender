from __future__ import annotations

from blender_mcp_bridge.commands.registry import register_command
from blender_mcp_bridge.modeling.recipes.bobcat import create_summit_bobcat as _create_summit_bobcat
from blender_mcp_bridge.modeling.recipes.bobcat_v2 import create_summit_bobcat_v2 as _create_summit_bobcat_v2
from blender_mcp_bridge.modeling.recipes.gather_drone_v1 import create_summit_gather_drone_v1 as _create_summit_gather_drone_v1
from blender_mcp_bridge.modeling.recipes.scavenger_v1 import create_summit_scavenger_v1 as _create_summit_scavenger_v1
from blender_mcp_bridge.modeling.recipes.zenox_ze_v1 import create_summit_zenox_ze_v1 as _create_summit_zenox_ze_v1
from blender_mcp_bridge.modeling.recipes.gentes_cyborg_v1 import create_summit_gentes_cyborg_v1 as _create_summit_gentes_cyborg_v1
from blender_mcp_bridge.modeling.recipes.kold_deposit_v1 import create_summit_kold_deposit_v1 as _create_summit_kold_deposit_v1
from blender_mcp_bridge.modeling.recipes.jaguar_afv_v1 import create_summit_jaguar_afv_v1 as _create_summit_jaguar_afv_v1
from blender_mcp_bridge.modeling.recipes.operations_center_v1 import (
    create_summit_operations_center_v1 as _create_summit_operations_center_v1,
)
from blender_mcp_bridge.modeling.recipes.servo_mk0_v2 import create_summit_servo_mk0_v2 as _create_summit_servo_mk0_v2
from blender_mcp_bridge.modeling.rts_validate import validate_rts_asset as _validate_rts_asset
from blender_mcp_bridge.modeling.validate.silhouette import (
    render_rts_silhouette_preview as _render_rts_silhouette_preview,
    validate_rts_silhouette as _validate_rts_silhouette,
)


@register_command("create_summit_bobcat")
def create_summit_bobcat(clear_existing: bool = True) -> dict:
    return _create_summit_bobcat(clear_existing=clear_existing)


@register_command("create_summit_bobcat_v2")
def create_summit_bobcat_v2(clear_existing: bool = True) -> dict:
    return _create_summit_bobcat_v2(clear_existing=clear_existing)


@register_command("create_summit_servo_mk0_v2")
def create_summit_servo_mk0_v2(clear_existing: bool = True) -> dict:
    return _create_summit_servo_mk0_v2(clear_existing=clear_existing)


@register_command("create_summit_kold_deposit_v1")
def create_summit_kold_deposit_v1(clear_existing: bool = True) -> dict:
    return _create_summit_kold_deposit_v1(clear_existing=clear_existing)


@register_command("create_summit_gentes_cyborg_v1")
def create_summit_gentes_cyborg_v1(clear_existing: bool = True) -> dict:
    return _create_summit_gentes_cyborg_v1(clear_existing=clear_existing)


@register_command("create_summit_gather_drone_v1")
def create_summit_gather_drone_v1(clear_existing: bool = True) -> dict:
    return _create_summit_gather_drone_v1(clear_existing=clear_existing)


@register_command("create_summit_scavenger_v1")
def create_summit_scavenger_v1(clear_existing: bool = True) -> dict:
    return _create_summit_scavenger_v1(clear_existing=clear_existing)


@register_command("create_summit_zenox_ze_v1")
def create_summit_zenox_ze_v1(clear_existing: bool = True) -> dict:
    return _create_summit_zenox_ze_v1(clear_existing=clear_existing)


@register_command("create_summit_operations_center_v1")
def create_summit_operations_center_v1(clear_existing: bool = True) -> dict:
    return _create_summit_operations_center_v1(clear_existing=clear_existing)


@register_command("create_summit_jaguar_afv_v1")
def create_summit_jaguar_afv_v1(clear_existing: bool = True) -> dict:
    return _create_summit_jaguar_afv_v1(clear_existing=clear_existing)


@register_command("validate_rts_asset")
def validate_rts_asset(
    root_name: str,
    asset_kind: str = "vehicle",
    reference_object: str | None = None,
) -> dict:
    return _validate_rts_asset(
        root_name=root_name,
        asset_kind=asset_kind,
        reference_object=reference_object,
    )


@register_command("validate_rts_silhouette")
def validate_rts_silhouette(
    root_name: str,
    asset_kind: str = "vehicle",
) -> dict:
    return _validate_rts_silhouette(root_name=root_name, asset_kind=asset_kind)


@register_command("render_rts_silhouette_preview")
def render_rts_silhouette_preview(
    root_name: str,
    output_path: str,
    camera_height_m: float = 35.0,
    resolution: int = 512,
) -> dict:
    return _render_rts_silhouette_preview(
        root_name=root_name,
        output_path=output_path,
        camera_height_m=camera_height_m,
        resolution=resolution,
    )
