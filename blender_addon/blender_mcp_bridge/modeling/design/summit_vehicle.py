"""Summit RTS vehicle design constants (Generals / RA2 inspired)."""

from __future__ import annotations

# Scale: 1 Blender unit = 1 meter. Forward = +Y.

BOBCAT_V2_LENGTH_M = 4.6
BOBCAT_V2_WIDTH_M = 2.3
BOBCAT_V2_HEIGHT_M = 1.55

# Animated pivot names — stable contract with Godot harvest animation.
BOBCAT_ANIMATED_PIVOTS = ("Bobcat_Arm_L", "Bobcat_Arm_R", "Bobcat_Bucket")

# Expected silhouette components (name substring match).
BOBCAT_SILHOUETTE_PARTS = {
    "cab": ("Cab",),
    "wheels": ("Wheel",),
    "arms": ("Arm_L", "Arm_R"),
    "bucket": ("Bucket",),
}
