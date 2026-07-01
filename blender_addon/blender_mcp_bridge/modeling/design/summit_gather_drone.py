"""Summit RTS Gather Drone (Robot harvester) design constants."""

from __future__ import annotations

GATHER_DRONE_ROOT_NAME = "GatherDrone"

GATHER_DRONE_ANIMATED_PIVOTS = (
    "GatherDrone_Body",
    "GatherDrone_Suction",
    "GatherDrone_Prop_FL",
    "GatherDrone_Prop_FR",
    "GatherDrone_Prop_RL",
    "GatherDrone_Prop_RR",
)

GATHER_DRONE_SILHOUETTE_PARTS = {
    "body": ("Chassis", "Cargo"),
    "props": ("Prop_",),
    "suction": ("Suction",),
}
