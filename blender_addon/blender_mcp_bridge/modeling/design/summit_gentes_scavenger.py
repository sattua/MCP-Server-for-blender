"""Summit RTS Gentes Scavenger (pickup harvester) design constants."""

from __future__ import annotations

SCAVENGER_ROOT_NAME = "GentesScavenger"

SCAVENGER_ANIMATED_PIVOTS = (
    "GentesScavenger_Arm_L",
    "GentesScavenger_Arm_R",
    "GentesScavenger_Bucket",
)

SCAVENGER_SILHOUETTE_PARTS = {
    "cab": ("Cab", "Cabin"),
    "wheels": ("Wheel",),
    "arms": ("Arm_L", "Arm_R"),
    "bucket": ("Bucket",),
    "bed": ("Bed", "Scrap"),
}
