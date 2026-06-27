"""Air wing role catalog."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from hoi4_templates.combat.air_wing import AirWingStats
from hoi4_templates.optimize.air_objectives import (
    air_cost_efficient_score,
    air_superiority_score,
    close_air_support_score,
    naval_strike_score,
    strategic_bombing_score,
)

# Land-based wings for most roles; carrier variants included for naval strike.
_LAND_WINGS = (
    "fighter",
    "cas",
    "nav_bomber",
    "tac_bomber",
    "heavy_fighter",
    "strat_bomber",
    "scout_plane",
    "jet_fighter",
    "jet_tac_bomber",
    "jet_strat_bomber",
)

_CARRIER_WINGS = (
    "cv_fighter",
    "cv_cas",
    "cv_nav_bomber",
)

_NAVAL_REGIONS = frozenset(
    {
        "pacific_islands",
        "north_america",
        "east_asia",
        "scandinavia",
        "north_africa",
        "middle_east",
    }
)


@dataclass(frozen=True)
class AirRole:
    name: str
    wing_pool: tuple[str, ...]
    objective: Callable[[AirWingStats], float]
    allow_carrier: bool = False

    def wing_pool_for(self, region: str) -> tuple[str, ...]:
        if self.allow_carrier and region in _NAVAL_REGIONS:
            return self.wing_pool + _CARRIER_WINGS
        return self.wing_pool


AIR_ROLES: tuple[AirRole, ...] = (
    AirRole(
        name="air_superiority",
        wing_pool=("fighter", "heavy_fighter", "jet_fighter"),
        objective=air_superiority_score,
    ),
    AirRole(
        name="close_air_support",
        wing_pool=("cas", "tac_bomber", "jet_tac_bomber"),
        objective=close_air_support_score,
    ),
    AirRole(
        name="strategic_bombing",
        wing_pool=("strat_bomber", "jet_strat_bomber", "tac_bomber"),
        objective=strategic_bombing_score,
    ),
    AirRole(
        name="naval_strike",
        wing_pool=("nav_bomber", "cas", "tac_bomber"),
        objective=naval_strike_score,
        allow_carrier=True,
    ),
    AirRole(
        name="cost_efficient",
        wing_pool=_LAND_WINGS,
        objective=air_cost_efficient_score,
    ),
)
