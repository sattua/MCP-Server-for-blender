"""Summit Human Jaguar AFV design constants."""

from __future__ import annotations

JAGUAR_AFV_ROOT_NAME = "JaguarAFV"

# Scale: 1 Blender unit = 1 meter. Forward = +Y.

JAGUAR_AFV_LENGTH_M = 4.2
JAGUAR_AFV_WIDTH_M = 2.4
JAGUAR_AFV_HEIGHT_M = 1.85

# Godot trace + turret contract — stable pivot names in GLB export.
JAGUAR_AFV_BODY_PIVOT = "JaguarAFV_Body"
JAGUAR_AFV_TURRET_PIVOT = "JaguarAFV_Turret"
JAGUAR_AFV_CANNON_PIVOT = "JaguarAFV_Cannon"
JAGUAR_AFV_COAX_PIVOT = "JaguarAFV_CoaxGun"

JAGUAR_AFV_ANIMATED_PIVOTS = (JAGUAR_AFV_BODY_PIVOT,)

JAGUAR_AFV_SILHOUETTE_PARTS = {
    "hull": ("Hull", "Track"),
    "turret": ("Turret",),
    "cannon": ("Cannon",),
    "wheels": ("Roadwheel",),
}
