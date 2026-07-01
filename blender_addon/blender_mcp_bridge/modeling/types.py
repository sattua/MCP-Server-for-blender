from __future__ import annotations

from dataclasses import dataclass, field

import bpy


@dataclass
class PartResult:
    """A mechanical component with a pivot object and child meshes."""

    root: bpy.types.Object
    meshes: list[bpy.types.Object] = field(default_factory=list)

    @property
    def tri_count(self) -> int:
        total = 0
        for obj in self.meshes:
            if obj.type != "MESH" or obj.data is None:
                continue
            for poly in obj.data.polygons:
                total += max(0, len(poly.vertices) - 2)
        return total
