"""Role catalog for the land-template matrix.

A Role pins down the inputs that the per-cell optimizer needs that are
not already captured by (region, era, wealth):

  * `line_pool`: which battalion types are allowed on the line.
  * `support_pool`: which support companies are allowed.
  * `max_per_type`: upper bound on how many of any given line type may
    appear. Keeps enumeration tractable and matches real HOI4 division
    composition (typical max is 14 for a main line type, 4 for a
    brigade-line type).
  * `min_per_type`: lower bound on a given type (used to force armor-led
    roles to keep a tank floor instead of degenerating into pure infantry).
  * `objective`: scoring function the optimizer maximises.

`applies_to` gates roles by (era, wealth). The space-marine role is the
only one that does not apply universally: it needs late-war heavy or
modern armor that only rich + post-1940 countries can field.

Pools here are intentionally conservative: they reference battalion names
that exist in vanilla HOI4 1.18 and skip exotic DLC-only units. If a
referenced name is absent from the parsed sub_units map the optimizer
just drops it silently, so the catalog tolerates DLC drift.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from hoi4_templates.combat.template import TemplateStats
from hoi4_templates.optimize.objectives import (
    cost_efficient_score,
    defensive_score,
    offensive_score,
    space_marine_score,
    support_score,
)


@dataclass(frozen=True)
class Role:
    """One row of the matrix: what to ask the optimizer for at a cell.

    `line_pool` is the default; `line_pool_override` can narrow the pool
    by (era, wealth) when the default would explode the search space. For
    example, offensive runs a separate sub-pool per armor class so the
    enumerator does not waste time mixing light, medium, and modern armor
    in the same template (which is never the right answer in HOI4).
    """

    name: str
    line_pool: tuple[str, ...]
    support_pool: tuple[str, ...]
    objective: Callable[[TemplateStats], float]
    max_per_type: Mapping[str, int] = field(default_factory=dict)
    min_per_type: Mapping[str, int] = field(default_factory=dict)
    applies_to: Callable[[str, str], bool] = field(
        default=lambda era, wealth: True
    )
    line_pool_override: Callable[[str, str], tuple[str, ...] | None] = field(
        default=lambda era, wealth: None
    )

    def line_pool_for(self, era: str, wealth: str) -> tuple[str, ...]:
        override = self.line_pool_override(era, wealth)
        if override is not None:
            return override
        return self.line_pool


# Caps that mirror real HOI4 division composition. "Main" battalions
# (infantry, motorized, mechanized, armor of any class) can stack to ~14;
# brigade-line battalions (artillery, AT, AA, tank-destroyer, SP-arty)
# stack to ~4. These also keep enumeration tractable: without them a
# 12-type pool with width target 27 +/- 2 explodes to millions of templates.
_MAIN_CAP = 14
_BRIGADE_CAP = 4

_MAIN_TYPES = (
    "infantry",
    "motorized",
    "mechanized",
    "light_armor",
    "medium_armor",
    "modern_armor",
    "heavy_armor",
    "super_heavy_armor",
    "marines",
    "mountaineers",
    "cavalry",
    "garrison",
)
_BRIGADE_TYPES = (
    "artillery_brigade",
    "anti_tank_brigade",
    "anti_air_brigade",
    "mot_artillery_brigade",
    "mot_anti_tank_brigade",
    "light_sp_artillery_brigade",
    "light_tank_destroyer_brigade",
    "medium_sp_artillery_brigade",
    "medium_tank_destroyer_brigade",
    "heavy_sp_artillery_brigade",
    "heavy_tank_destroyer_brigade",
)


def _caps_for(pool: tuple[str, ...]) -> dict[str, int]:
    out: dict[str, int] = {}
    for name in pool:
        if name in _BRIGADE_TYPES:
            out[name] = _BRIGADE_CAP
        elif name in _MAIN_TYPES:
            out[name] = _MAIN_CAP
    return out


# Support companies that are useful across most roles. Specialised supports
# (artillery, anti_tank, anti_air) join role-specific pools. Keeping the
# common set small bounds the 2^N subset enumeration that runs per skeleton.
_COMMON_SUPPORT = (
    "engineer",
    "recon",
    "military_police",
    "maintenance_company",
    "logistics_company",
)


_OFFENSIVE_LINE = (
    "infantry",
    "motorized",
    "mechanized",
    "light_armor",
    "medium_armor",
    "modern_armor",
    "mot_artillery_brigade",
    "mot_anti_tank_brigade",
    "artillery_brigade",
    "anti_tank_brigade",
)


# (era, wealth) -> offensive line pool. Hand-tuned to keep the enumerator's
# search space bounded: a typical offensive division mixes one infantry-
# class + one armor class + 1-2 brigade types, so we omit redundant tiers
# that the optimizer would never pick anyway. Poor cells skip armor; middle
# and rich cells get the era's best armor class only.
_OFFENSIVE_POOLS_BY_CELL: dict[tuple[str, str], tuple[str, ...]] = {
    ("pre_1940", "poor"): (
        "infantry",
        "motorized",
        "mot_artillery_brigade",
        "mot_anti_tank_brigade",
        "artillery_brigade",
        "anti_tank_brigade",
    ),
    ("pre_1940", "middle"): (
        "infantry",
        "motorized",
        "light_armor",
        "mot_artillery_brigade",
        "mot_anti_tank_brigade",
    ),
    ("pre_1940", "rich"): (
        "motorized",
        "light_armor",
        "mot_artillery_brigade",
        "mot_anti_tank_brigade",
    ),
    ("post_1940", "poor"): (
        "infantry",
        "motorized",
        "mot_artillery_brigade",
        "mot_anti_tank_brigade",
        "artillery_brigade",
        "anti_tank_brigade",
    ),
    ("post_1940", "middle"): (
        "motorized",
        "mechanized",
        "medium_armor",
        "mot_artillery_brigade",
        "mot_anti_tank_brigade",
    ),
    ("post_1940", "rich"): (
        "mechanized",
        "modern_armor",
        "mot_artillery_brigade",
        "mot_anti_tank_brigade",
    ),
}


def _offensive_pool_for(era: str, wealth: str) -> tuple[str, ...] | None:
    return _OFFENSIVE_POOLS_BY_CELL.get((era, wealth))

_DEFENSIVE_LINE = (
    "infantry",
    "marines",
    "mountaineers",
    "garrison",
    "artillery_brigade",
    "anti_tank_brigade",
    "anti_air_brigade",
)

_SUPPORT_LINE = (
    "cavalry",
    "infantry",
    "garrison",
)

_COST_EFFICIENT_LINE = (
    "infantry",
    "motorized",
    "artillery_brigade",
    "anti_tank_brigade",
)

_SPACE_MARINE_LINE = (
    "heavy_armor",
    "modern_armor",
    "super_heavy_armor",
    "mechanized",
    "motorized",
    "heavy_sp_artillery_brigade",
    "heavy_tank_destroyer_brigade",
)


def _space_marine_applies(era: str, wealth: str) -> bool:
    return era == "post_1940" and wealth == "rich"


ROLES: tuple[Role, ...] = (
    Role(
        name="offensive",
        line_pool=_OFFENSIVE_LINE,
        support_pool=_COMMON_SUPPORT + ("artillery", "anti_tank"),
        objective=offensive_score,
        max_per_type=_caps_for(_OFFENSIVE_LINE),
        line_pool_override=_offensive_pool_for,
    ),
    Role(
        name="defensive",
        line_pool=_DEFENSIVE_LINE,
        support_pool=_COMMON_SUPPORT + ("anti_tank", "anti_air"),
        objective=defensive_score,
        max_per_type=_caps_for(_DEFENSIVE_LINE),
    ),
    Role(
        name="support",
        line_pool=_SUPPORT_LINE,
        support_pool=_COMMON_SUPPORT,
        objective=support_score,
        max_per_type=_caps_for(_SUPPORT_LINE),
    ),
    Role(
        name="cost_efficient",
        line_pool=_COST_EFFICIENT_LINE,
        support_pool=_COMMON_SUPPORT + ("artillery",),
        objective=cost_efficient_score,
        max_per_type=_caps_for(_COST_EFFICIENT_LINE),
    ),
    Role(
        name="space_marine",
        line_pool=_SPACE_MARINE_LINE,
        support_pool=_COMMON_SUPPORT + ("anti_tank", "anti_air"),
        objective=space_marine_score,
        max_per_type=_caps_for(_SPACE_MARINE_LINE),
        min_per_type={"heavy_armor": 3},
        applies_to=_space_marine_applies,
    ),
)


def roles_for_cell(era: str, wealth: str) -> list[Role]:
    """Return the subset of ROLES that apply to a given (era, wealth) cell."""
    return [r for r in ROLES if r.applies_to(era, wealth)]
