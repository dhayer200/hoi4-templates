"""Parse naval ship definitions from common/units/*.txt ship files.

Phase 13: wire into a naval task-force optimizer (screens, caps, subs).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .units import SubUnit, parse_units_file

_SHIP_FILES = (
    "submarine.txt",
    "destroyer.txt",
    "light_cruiser.txt",
    "heavy_cruiser.txt",
    "battlecruiser.txt",
    "battleship.txt",
    "carrier.txt",
)


@dataclass
class ShipClass:
    name: str
    sub_unit: SubUnit
    categories: list[str] = field(default_factory=list)


def parse_naval_units(units_dir: Path) -> list[ShipClass]:
    ships: list[ShipClass] = []
    for filename in _SHIP_FILES:
        path = units_dir / filename
        if not path.exists():
            continue
        for su in parse_units_file(path):
            ships.append(
                ShipClass(name=su.name, sub_unit=su, categories=su.categories)
            )
    return ships
