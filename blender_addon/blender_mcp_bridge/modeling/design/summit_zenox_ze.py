"""Summit RTS Zenox Ze (harvester) design constants."""

from __future__ import annotations

ZE_ROOT_NAME = "ZenoxZe"

ZE_TAIL_COUNT = 8

ZE_ANIMATED_PIVOTS = (
    "ZenoxZe_Body",
    "ZenoxZe_Harvest",
    *(f"ZenoxZe_Tail_{index:02d}" for index in range(ZE_TAIL_COUNT)),
)

ZE_SILHOUETTE_PARTS = {
    "head": ("Head",),
    "body": ("Body", "Mid"),
    "tails": ("Tail", "Flagellum"),
    "eyes": ("Eye",),
}
