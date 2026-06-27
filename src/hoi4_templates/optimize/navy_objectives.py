"""Naval task-force objective functions."""

from __future__ import annotations

from hoi4_templates.combat.ship import ShipStats

_EPSILON = 1e-6


def screen_score(stats: ShipStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    return (stats.naval_dominance + stats.anti_air_attack * 2) / stats.build_cost_ic


def capital_score(stats: ShipStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    power = stats.lg_armor_piercing + stats.hg_armor_piercing + stats.naval_dominance
    return power / stats.build_cost_ic


def submarine_score(stats: ShipStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    stealth = max(0.0, 100.0 - stats.sub_visibility)
    return (stats.naval_dominance + stealth * 0.5) / stats.build_cost_ic


def balanced_score(stats: ShipStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    power = (
        stats.naval_dominance
        + stats.anti_air_attack
        + stats.lg_armor_piercing * 0.5
    )
    return power / stats.build_cost_ic


def navy_cost_efficient_score(stats: ShipStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    return stats.naval_dominance / stats.build_cost_ic
