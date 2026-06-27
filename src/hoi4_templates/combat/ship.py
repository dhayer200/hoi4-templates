"""Naval ship stat roll-up from hull equipment variants."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit


@dataclass
class ShipStats:
    ship_type: str
    count: int
    build_cost_ic: float = 0.0
    naval_dominance: float = 0.0
    lg_armor_piercing: float = 0.0
    hg_armor_piercing: float = 0.0
    anti_air_attack: float = 0.0
    naval_speed: float = 0.0
    naval_range: float = 0.0
    sub_visibility: float = 0.0
    surface_visibility: float = 0.0

    def as_dict(self) -> dict[str, float]:
        return {
            "count": float(self.count),
            "build_cost_ic": self.build_cost_ic,
            "naval_dominance": self.naval_dominance,
            "lg_armor_piercing": self.lg_armor_piercing,
            "hg_armor_piercing": self.hg_armor_piercing,
            "anti_air_attack": self.anti_air_attack,
            "naval_speed": self.naval_speed,
            "naval_range": self.naval_range,
            "sub_visibility": self.sub_visibility,
            "surface_visibility": self.surface_visibility,
        }


def ship_equipment(
    ship: SubUnit, equipment_for: Mapping[str, Equipment]
) -> Equipment | None:
    for archetype in ship.need:
        eq = equipment_for.get(archetype)
        if eq is not None:
            return eq
    return None


def ship_stats(
    ship: SubUnit,
    equipment_for: Mapping[str, Equipment],
    *,
    count: int = 1,
) -> ShipStats | None:
    eq = ship_equipment(ship, equipment_for)
    if (
        eq is None
        or count <= 0
        or not math.isfinite(eq.build_cost_ic)
        or eq.build_cost_ic <= 0
    ):
        return None
    return ShipStats(
        ship_type=ship.name,
        count=count,
        build_cost_ic=eq.build_cost_ic * count,
        naval_dominance=eq.naval_dominance_factor * count,
        lg_armor_piercing=eq.lg_armor_piercing * count,
        hg_armor_piercing=eq.hg_armor_piercing * count,
        anti_air_attack=eq.anti_air_attack * count,
        naval_speed=eq.naval_speed,
        naval_range=eq.naval_range,
        sub_visibility=eq.sub_visibility,
        surface_visibility=eq.surface_visibility,
    )
