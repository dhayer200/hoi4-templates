"""Parse air wing definitions from common/units/air.txt and related files.

Phase 12: wire into an air-template optimizer mirroring the land matrix.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .units import SubUnit, parse_units_file


@dataclass
class AirWing:
    """One deployable air wing type (fighter, CAS, bomber, …)."""

    name: str
    sub_unit: SubUnit
    categories: list[str] = field(default_factory=list)


def parse_air_units(units_dir: Path) -> list[AirWing]:
    """Return air wing entries from vanilla unit files."""
    air_file = units_dir / "air.txt"
    if not air_file.exists():
        return []
    wings: list[AirWing] = []
    for su in parse_units_file(air_file):
        if "category_air" in su.categories or su.group == "air":
            wings.append(AirWing(name=su.name, sub_unit=su, categories=su.categories))
    return wings
