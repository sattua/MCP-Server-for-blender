"""Summit RTS biped robot design constants."""

from __future__ import annotations

SERVO_MK0_HEIGHT_M = 1.6
SERVO_MK0_ROOT_NAME = "ServoMk0"

# Animated pivots — Godot UnitAnimationController (idle / walk / attack).
SERVO_MK0_ANIMATED_PIVOTS = ("ServoMk0_Body", "ServoMk0_Leg_L", "ServoMk0_Leg_R", "ServoMk0_Gun")

SERVO_MK0_SILHOUETTE_PARTS = {
    "torso": ("Torso", "Shield"),
    "legs": ("Leg_L", "Leg_R"),
    "gun": ("Gun", "Barrel"),
}
