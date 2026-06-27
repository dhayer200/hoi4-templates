"""Air wing objective functions."""

from __future__ import annotations

from hoi4_templates.combat.air_wing import AirWingStats

_EPSILON = 1e-6


def air_superiority_score(stats: AirWingStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    power = stats.air_attack + 0.5 * stats.air_agility + stats.air_superiority * 10
    return power / stats.build_cost_ic


def close_air_support_score(stats: AirWingStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    return (stats.air_ground_attack + 0.3 * stats.air_attack) / stats.build_cost_ic


def strategic_bombing_score(stats: AirWingStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    return stats.strategic_bombing / stats.build_cost_ic


def naval_strike_score(stats: AirWingStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    power = stats.naval_strike_attack + 0.2 * stats.naval_strike_targetting
    return power / stats.build_cost_ic


def air_cost_efficient_score(stats: AirWingStats) -> float:
    if stats.build_cost_ic <= 0:
        return 0.0
    power = (
        stats.air_attack
        + stats.air_ground_attack
        + stats.strategic_bombing
        + stats.naval_strike_attack
    )
    return power / stats.build_cost_ic
