from __future__ import annotations

import json
from pathlib import Path

import bpy

from blender_mcp_bridge.commands.registry import register_command
from blender_mcp_bridge.config import load_bridge_config


@register_command("export_gltf")
def export_gltf(
    output_path: str,
    export_format: str = "GLB",
    action_names: list[str] | None = None,
    apply_transform: bool = True,
) -> dict:
    path = Path(output_path).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)

    fmt = export_format.upper()
    if fmt not in {"GLB", "GLTF_SEPARATE", "GLTF_EMBEDDED"}:
        raise ValueError("export_format must be GLB, GLTF_SEPARATE, or GLTF_EMBEDDED")

    export_kwargs: dict = {
        "filepath": str(path),
        "export_format": fmt,
        "use_selection": False,
        "export_apply": apply_transform,
        "export_animations": True,
        "export_skins": True,
        "export_texcoords": True,
        "export_normals": True,
        "export_materials": "EXPORT",
        "export_image_format": "AUTO",
    }

    if action_names:
        actions = []
        for name in action_names:
            action = bpy.data.actions.get(name)
            if action is None:
                raise ValueError(f"Action '{name}' not found for export")
            actions.append(action)
        export_kwargs["export_force_sampling"] = True

    bpy.ops.export_scene.gltf(**export_kwargs)

    return {
        "output_path": str(path),
        "format": fmt,
        "size_bytes": path.stat().st_size if path.is_file() else 0,
        "actions_requested": action_names,
    }


@register_command("export_to_summit")
def export_to_summit(
    target_key: str,
    filename: str,
    export_format: str = "GLB",
    action_names: list[str] | None = None,
) -> dict:
    config = load_bridge_config()
    targets = config.get("export_targets", {})
    if target_key not in targets:
        raise ValueError(
            f"Unknown target_key '{target_key}'. Configured: {list(targets.keys())}"
        )

    output_path = Path(targets[target_key]) / filename
    return export_gltf(
        output_path=str(output_path),
        export_format=export_format,
        action_names=action_names,
        apply_transform=True,
    )


@register_command("render_preview")
def render_preview(
    output_path: str,
    frame: int | None = None,
    resolution_x: int = 512,
    resolution_y: int = 512,
) -> dict:
    path = Path(output_path).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)

    scene = bpy.context.scene
    if frame is not None:
        scene.frame_set(int(frame))

    scene.render.resolution_x = int(resolution_x)
    scene.render.resolution_y = int(resolution_y)
    scene.render.filepath = str(path)
    scene.render.image_settings.file_format = "PNG"

    if scene.camera is None:
        raise ValueError("No active camera in scene. Add a camera for preview renders.")

    bpy.ops.render.render(write_still=True)
    return {"output_path": str(path), "frame": scene.frame_current}
