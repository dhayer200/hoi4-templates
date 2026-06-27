"""Air wing stat roll-up from equipment variants."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit


@dataclass
class AirWingStats:
    wing_type: str
    plane_count: int
    air_attack: float = 0.0
    air_agility: float = 0.0
    air_defence: float = 0.0
    air_ground_attack: float = 0.0
    air_superiority: float = 0.0
    naval_strike_attack: float = 0.0
    naval_strike_targetting: float = 0.0
    strategic_bombing: float = 0.0
    air_range: float = 0.0
    build_cost_ic: float = 0.0

    def as_dict(self) -> dict[str, float]:
        return {
            "plane_count": float(self.plane_count),
            "air_attack": self.air_attack,
            "air_agility": self.air_agility,
            "air_defence": self.air_defence,
            "air_ground_attack": self.air_ground_attack,
            "air_superiority": self.air_superiority,
            "naval_strike_attack": self.naval_strike_attack,
            "naval_strike_targetting": self.naval_strike_targetting,
            "strategic_bombing": self.strategic_bombing,
            "air_range": self.air_range,
            "build_cost_ic": self.build_cost_ic,
        }


def default_wing_size(wing: SubUnit, *, carrier: bool = False) -> int:
    if carrier and wing.carrier_air_wing_size > 0:
        return wing.carrier_air_wing_size
    if wing.land_air_wing_size > 0:
        return wing.land_air_wing_size
    return 100


def wing_equipment(
    wing: SubUnit, equipment_for: Mapping[str, Equipment]
) -> Equipment | None:
    for archetype in wing.need:
        eq = equipment_for.get(archetype)
        if eq is not None:
            return eq
    return None


def wing_stats(
    wing: SubUnit,
    equipment_for: Mapping[str, Equipment],
    *,
    plane_count: int | None = None,
    carrier: bool = False,
) -> AirWingStats | None:
    eq = wing_equipment(wing, equipment_for)
    if eq is None or not math.isfinite(eq.build_cost_ic) or eq.build_cost_ic <= 0:
        return None
    count = plane_count if plane_count is not None else default_wing_size(
        wing, carrier=carrier
    )
    if count <= 0:
        return None
    return AirWingStats(
        wing_type=wing.name,
        plane_count=count,
        air_attack=eq.air_attack * count,
        air_agility=eq.air_agility * count,
        air_defence=eq.air_defence * count,
        air_ground_attack=eq.air_ground_attack * count,
        air_superiority=eq.air_superiority * count,
        naval_strike_attack=eq.naval_strike_attack * count,
        naval_strike_targetting=eq.naval_strike_targetting * count,
        strategic_bombing=eq.strategic_bombing * count,
        air_range=eq.air_range,
        build_cost_ic=eq.build_cost_ic * count,
    )
