"""Summit RTS Gentes faction design constants."""

from __future__ import annotations

GENTES_CYBORG_HEIGHT_M = 1.75
GENTES_CYBORG_ROOT_NAME = "GentesCyborg"

GENTES_CYBORG_ANIMATED_PIVOTS = (
    "GentesCyborg_Body",
    "GentesCyborg_Leg_L",
    "GentesCyborg_Leg_R",
    "GentesCyborg_Arm_L",
    "GentesCyborg_Arm_R",
    "GentesCyborg_Gun",
)

GENTES_CYBORG_SILHOUETTE_PARTS = {
    "torso": ("Torso", "Chest"),
    "legs": ("Leg_L", "Leg_R"),
    "arms": ("Arm_L", "Arm_R", "Gun"),
    "head": ("Head",),
}
