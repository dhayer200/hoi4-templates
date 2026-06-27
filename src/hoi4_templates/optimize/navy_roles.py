"""Naval task-force role catalog."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from hoi4_templates.combat.ship import ShipStats
from hoi4_templates.optimize.navy_objectives import (
    balanced_score,
    capital_score,
    navy_cost_efficient_score,
    screen_score,
    submarine_score,
)


@dataclass(frozen=True)
class NavyRole:
    name: str
    ship_pool: tuple[str, ...]
    objective: Callable[[ShipStats], float]
    max_ships: int = 12


NAVY_ROLES: tuple[NavyRole, ...] = (
    NavyRole(
        name="screen",
        ship_pool=("destroyer", "light_cruiser"),
        objective=screen_score,
        max_ships=16,
    ),
    NavyRole(
        name="capital",
        ship_pool=("battleship", "battlecruiser", "heavy_cruiser"),
        objective=capital_score,
        max_ships=6,
    ),
    NavyRole(
        name="submarine",
        ship_pool=("submarine",),
        objective=submarine_score,
        max_ships=20,
    ),
    NavyRole(
        name="balanced",
        ship_pool=("destroyer", "light_cruiser", "carrier", "heavy_cruiser"),
        objective=balanced_score,
        max_ships=10,
    ),
    NavyRole(
        name="cost_efficient",
        ship_pool=("destroyer", "submarine", "light_cruiser"),
        objective=navy_cost_efficient_score,
        max_ships=16,
    ),
)
