from __future__ import annotations

import bpy

M_BODY = "M_Body"
M_TEAM_TRIM = "M_TeamTrim"
M_TEAM_LED = "M_TeamLED"
M_GLASS_DARK = "M_GlassDark"
M_LIGHT = "M_Light"


def get_or_create_material(name: str, color: tuple[float, float, float, float]) -> bpy.types.Material:
    material = bpy.data.materials.get(name)
    if material is None:
        material = bpy.data.materials.new(name=name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    principled = nodes.get("Principled BSDF")
    if principled is None:
        principled = nodes.new("ShaderNodeBsdfPrincipled")
    principled.inputs["Base Color"].default_value = color
    principled.inputs["Roughness"].default_value = 0.55
    principled.inputs["Metallic"].default_value = 0.15
    return material


def ensure_summit_materials() -> dict[str, str]:
    get_or_create_material(M_BODY, (0.22, 0.24, 0.26, 1.0))
    get_or_create_material(M_TEAM_TRIM, (0.55, 0.58, 0.62, 1.0))
    led = get_or_create_material(M_TEAM_LED, (0.45, 0.48, 0.52, 1.0))
    led_principled = led.node_tree.nodes["Principled BSDF"]
    if "Emission Color" in led_principled.inputs:
        led_principled.inputs["Emission Color"].default_value = (0.5, 0.85, 1.0, 1.0)
    if "Emission Strength" in led_principled.inputs:
        led_principled.inputs["Emission Strength"].default_value = 1.2
    get_or_create_material(M_GLASS_DARK, (0.06, 0.07, 0.09, 1.0))
    light = get_or_create_material(M_LIGHT, (0.92, 0.88, 0.65, 1.0))
    principled = light.node_tree.nodes["Principled BSDF"]
    if "Emission Color" in principled.inputs:
        principled.inputs["Emission Color"].default_value = (0.95, 0.9, 0.7, 1.0)
    if "Emission Strength" in principled.inputs:
        principled.inputs["Emission Strength"].default_value = 0.35
    return {
        "body": M_BODY,
        "team_trim": M_TEAM_TRIM,
        "team_led": M_TEAM_LED,
        "glass_dark": M_GLASS_DARK,
        "light": M_LIGHT,
    }


def assign_material(obj: bpy.types.Object, material_name: str, slot_index: int = 0) -> None:
    material = bpy.data.materials.get(material_name)
    if material is None:
        raise ValueError(f"Material '{material_name}' not found")
    if obj.data is None or obj.type != "MESH":
        raise ValueError(f"Object '{obj.name}' is not a mesh")
    mesh = obj.data
    while len(mesh.materials) <= slot_index:
        mesh.materials.append(None)
    mesh.materials[slot_index] = material
