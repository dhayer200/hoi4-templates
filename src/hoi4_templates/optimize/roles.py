"""Role catalog for the land-template matrix.

Roles pin down line pools, the three TAOG 1.19 support layers, objective
functions, and per-type caps. Army HQ templates are a separate role gated
to post-1940 rich countries (TAOG content).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from hoi4_templates.combat.template import TemplateStats
from hoi4_templates.optimize.objectives import (
    cost_efficient_score,
    defensive_score,
    hq_command_score,
    offensive_score,
    space_marine_score,
    support_score,
)


@dataclass(frozen=True)
class Role:
    name: str
    line_pool: tuple[str, ...]
    frontline_support_pool: tuple[str, ...]
    regimental_support_pool: tuple[str, ...]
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


# TAOG 1.19 support layers — conservative vanilla pools.
_FRONTLINE_SUPPORT = (
    "engineer",
    "recon",
    "mot_recon",
    "light_tank_recon",
    "anti_tank",
    "anti_air",
)

_REGIMENTAL_SUPPORT = (
    "field_guns",
    "fire_support",
    "mot_fire_support",
    "rocket_battery",
    "anti_air_battery",
    "anti_tank_battery",
)

_BACKLINE_SUPPORT = (
    "maintenance_company",
    "logistics_company",
    "field_hospital",
    "signal_company",
    "military_police",
    "artillery",
    "rocket_artillery",
)

_HQ_LINE = (
    "hq_infantry",
    "hq_motorized",
    "hq_light_armor",
    "hq_medium_armor",
    "hq_heavy_armor",
    "hq_paratrooper",
)

_HQ_SUPPORT = (
    "hq_support_company",
    "hq_engineer",
    "hq_recon",
    "hq_signal",
    "hq_logistics",
    "hq_maintenance",
    "hq_field_hospital",
    "hq_military_police",
    "hq_air_liaison",
    "hq_naval_liaison",
    "hq_specops",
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


def _hq_applies(era: str, wealth: str) -> bool:
    return era == "post_1940" and wealth == "rich"


ROLES: tuple[Role, ...] = (
    Role(
        name="offensive",
        line_pool=_OFFENSIVE_LINE,
        frontline_support_pool=_FRONTLINE_SUPPORT,
        regimental_support_pool=_REGIMENTAL_SUPPORT,
        support_pool=_BACKLINE_SUPPORT + ("artillery",),
        objective=offensive_score,
        max_per_type=_caps_for(_OFFENSIVE_LINE),
        line_pool_override=_offensive_pool_for,
    ),
    Role(
        name="defensive",
        line_pool=_DEFENSIVE_LINE,
        frontline_support_pool=_FRONTLINE_SUPPORT,
        regimental_support_pool=_REGIMENTAL_SUPPORT,
        support_pool=_BACKLINE_SUPPORT + ("anti_air",),
        objective=defensive_score,
        max_per_type=_caps_for(_DEFENSIVE_LINE),
    ),
    Role(
        name="support",
        line_pool=_SUPPORT_LINE,
        frontline_support_pool=("recon",),
        regimental_support_pool=(),
        support_pool=_BACKLINE_SUPPORT,
        objective=support_score,
        max_per_type=_caps_for(_SUPPORT_LINE),
    ),
    Role(
        name="cost_efficient",
        line_pool=_COST_EFFICIENT_LINE,
        frontline_support_pool=("engineer", "recon"),
        regimental_support_pool=("field_guns", "fire_support"),
        support_pool=_BACKLINE_SUPPORT,
        objective=cost_efficient_score,
        max_per_type=_caps_for(_COST_EFFICIENT_LINE),
    ),
    Role(
        name="space_marine",
        line_pool=_SPACE_MARINE_LINE,
        frontline_support_pool=_FRONTLINE_SUPPORT,
        regimental_support_pool=_REGIMENTAL_SUPPORT,
        support_pool=_BACKLINE_SUPPORT,
        objective=space_marine_score,
        max_per_type=_caps_for(_SPACE_MARINE_LINE),
        min_per_type={"heavy_armor": 3},
        applies_to=_space_marine_applies,
    ),
    Role(
        name="army_hq",
        line_pool=_HQ_LINE,
        frontline_support_pool=_HQ_SUPPORT,
        regimental_support_pool=(),
        support_pool=(),
        objective=hq_command_score,
        max_per_type={name: 1 for name in _HQ_LINE},
        applies_to=_hq_applies,
    ),
)


def roles_for_cell(era: str, wealth: str) -> list[Role]:
    return [r for r in ROLES if r.applies_to(era, wealth)]
