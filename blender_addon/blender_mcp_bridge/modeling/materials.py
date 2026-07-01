from __future__ import annotations

import bpy

M_BODY = "M_Body"
M_TEAM_TRIM = "M_TeamTrim"
M_TEAM_LED = "M_TeamLED"
M_GLASS_DARK = "M_GlassDark"
M_LIGHT = "M_Light"
M_ROCK = "M_Rock"
M_KOLD_GOLD = "M_KoldGold"
M_FLESH = "M_Flesh"
M_GENTES_PAINT = "M_GentesPaint"
M_GENTES_RUST = "M_GentesRust"
M_GENTES_METAL = "M_GentesMetal"
M_GENTES_RUBBER = "M_GentesRubber"
M_GENTES_SCRAP = "M_GentesScrap"
M_GENTES_TRIM = "M_GentesTrim"
M_ZENOX_FLESH = "M_ZenoxFlesh"
M_ZENOX_EYE = "M_ZenoxEye"
M_ZENOX_MASK = "M_ZenoxMask"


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


def ensure_prop_materials() -> dict[str, str]:
    """Materials for static map props (resource deposits, etc.)."""
    rock = get_or_create_material(M_ROCK, (0.28, 0.26, 0.24, 1.0))
    rock_principled = rock.node_tree.nodes["Principled BSDF"]
    rock_principled.inputs["Roughness"].default_value = 0.82
    rock_principled.inputs["Metallic"].default_value = 0.05

    gold = get_or_create_material(M_KOLD_GOLD, (0.98, 0.76, 0.18, 1.0))
    gold_principled = gold.node_tree.nodes["Principled BSDF"]
    gold_principled.inputs["Roughness"].default_value = 0.38
    gold_principled.inputs["Metallic"].default_value = 1.0
    if "Emission Color" in gold_principled.inputs:
        gold_principled.inputs["Emission Color"].default_value = (0.95, 0.72, 0.15, 1.0)
    if "Emission Strength" in gold_principled.inputs:
        gold_principled.inputs["Emission Strength"].default_value = 0.12

    return {"rock": M_ROCK, "kold_gold": M_KOLD_GOLD}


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
    flesh = get_or_create_material(M_FLESH, (0.62, 0.48, 0.4, 1.0))
    flesh_principled = flesh.node_tree.nodes["Principled BSDF"]
    flesh_principled.inputs["Roughness"].default_value = 0.72
    flesh_principled.inputs["Metallic"].default_value = 0.0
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
        "flesh": M_FLESH,
        "light": M_LIGHT,
    }


def ensure_gentes_weathered_materials() -> dict[str, str]:
    """Faded paint, rust, and worn rubber for Gentes scavenger vehicles."""
    paint = get_or_create_material(M_GENTES_PAINT, (0.4, 0.24, 0.14, 1.0))
    paint_principled = paint.node_tree.nodes["Principled BSDF"]
    paint_principled.inputs["Roughness"].default_value = 0.82
    paint_principled.inputs["Metallic"].default_value = 0.18

    rust = get_or_create_material(M_GENTES_RUST, (0.58, 0.3, 0.1, 1.0))
    rust_principled = rust.node_tree.nodes["Principled BSDF"]
    rust_principled.inputs["Roughness"].default_value = 0.94
    rust_principled.inputs["Metallic"].default_value = 0.72

    metal = get_or_create_material(M_GENTES_METAL, (0.26, 0.2, 0.16, 1.0))
    metal_principled = metal.node_tree.nodes["Principled BSDF"]
    metal_principled.inputs["Roughness"].default_value = 0.76
    metal_principled.inputs["Metallic"].default_value = 0.52

    rubber = get_or_create_material(M_GENTES_RUBBER, (0.05, 0.04, 0.04, 1.0))
    rubber_principled = rubber.node_tree.nodes["Principled BSDF"]
    rubber_principled.inputs["Roughness"].default_value = 0.96
    rubber_principled.inputs["Metallic"].default_value = 0.02

    scrap = get_or_create_material(M_GENTES_SCRAP, (0.52, 0.42, 0.26, 1.0))
    scrap_principled = scrap.node_tree.nodes["Principled BSDF"]
    scrap_principled.inputs["Roughness"].default_value = 0.68
    scrap_principled.inputs["Metallic"].default_value = 0.55

    trim = get_or_create_material(M_GENTES_TRIM, (0.64, 0.36, 0.14, 1.0))
    trim_principled = trim.node_tree.nodes["Principled BSDF"]
    trim_principled.inputs["Roughness"].default_value = 0.7
    trim_principled.inputs["Metallic"].default_value = 0.35
    if "Emission Color" in trim_principled.inputs:
        trim_principled.inputs["Emission Color"].default_value = (0.55, 0.28, 0.08, 1.0)
    if "Emission Strength" in trim_principled.inputs:
        trim_principled.inputs["Emission Strength"].default_value = 0.08

    dirty_glass = get_or_create_material(f"{M_GLASS_DARK}_Dirty", (0.1, 0.08, 0.06, 1.0))
    dirty_glass_principled = dirty_glass.node_tree.nodes["Principled BSDF"]
    dirty_glass_principled.inputs["Roughness"].default_value = 0.35
    dirty_glass_principled.inputs["Metallic"].default_value = 0.05

    return {
        "paint": M_GENTES_PAINT,
        "rust": M_GENTES_RUST,
        "metal": M_GENTES_METAL,
        "rubber": M_GENTES_RUBBER,
        "scrap": M_GENTES_SCRAP,
        "trim": M_GENTES_TRIM,
        "glass_dirty": f"{M_GLASS_DARK}_Dirty",
    }


GENTES_WEATHERED_BODY_MATERIALS = (
    M_GENTES_PAINT,
    M_GENTES_RUST,
    M_GENTES_METAL,
    M_GENTES_SCRAP,
    M_BODY,
)


def ensure_zenox_materials() -> dict[str, str]:
    """Organic Zenox palette — skin, mask, and Spider-Man-style eye lenses."""
    flesh = get_or_create_material(M_ZENOX_FLESH, (0.74, 0.58, 0.5, 1.0))
    flesh_principled = flesh.node_tree.nodes["Principled BSDF"]
    flesh_principled.inputs["Roughness"].default_value = 0.68
    flesh_principled.inputs["Metallic"].default_value = 0.0
    if "Subsurface Weight" in flesh_principled.inputs:
        flesh_principled.inputs["Subsurface Weight"].default_value = 0.18
    if "Subsurface Color" in flesh_principled.inputs:
        flesh_principled.inputs["Subsurface Color"].default_value = (0.85, 0.45, 0.42, 1.0)

    mask = get_or_create_material(M_ZENOX_MASK, (0.1, 0.08, 0.12, 1.0))
    mask_principled = mask.node_tree.nodes["Principled BSDF"]
    mask_principled.inputs["Roughness"].default_value = 0.55
    mask_principled.inputs["Metallic"].default_value = 0.12

    eye = get_or_create_material(M_ZENOX_EYE, (0.94, 0.97, 1.0, 1.0))
    eye_principled = eye.node_tree.nodes["Principled BSDF"]
    eye_principled.inputs["Roughness"].default_value = 0.22
    eye_principled.inputs["Metallic"].default_value = 0.0
    if "Emission Color" in eye_principled.inputs:
        eye_principled.inputs["Emission Color"].default_value = (0.85, 0.92, 1.0, 1.0)
    if "Emission Strength" in eye_principled.inputs:
        eye_principled.inputs["Emission Strength"].default_value = 0.25

    return {"flesh": M_ZENOX_FLESH, "mask": M_ZENOX_MASK, "eye": M_ZENOX_EYE}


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
