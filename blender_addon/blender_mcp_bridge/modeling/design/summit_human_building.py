"""Summit RTS Human building design constants."""

from __future__ import annotations

OPERATIONS_CENTER_ROOT_NAME = "HumanOperationsCenter"
OPERATIONS_CENTER_FOOTPRINT_M = 3.0

OPERATIONS_CENTER_ANIMATED_PIVOTS = (
    "HumanOperationsCenter_Whirly_L_Rotor",
    "HumanOperationsCenter_Whirly_R_Rotor",
)

OPERATIONS_CENTER_SILHOUETTE_PARTS = {
    "slab": ("Slab", "Plinth"),
    "wings": ("Wing",),
    "lobby": ("Lobby", "Canopy"),
    "vents": ("Whirly",),
}
