"""Role-specific objective functions for ranking templates.

Each objective takes a TemplateStats and returns a scalar score (higher is
better). The optimizer enumerates candidates and picks the maximum.

Roles map to the design intent in the project plan:
- offensive: line-breaker. Maximize attack power per width subject to
  staying upright (org and defense floors).
- defensive: holds ground. Maximize defense * org per width.
- support: cheap garrison filler. Maximize attack-per-IC subject to a
  minimum-power floor.
- cost_efficient: maximize total combat power per IC, no width focus.
"""

from __future__ import annotations

from hoi4_templates.combat.template import TemplateStats

# A small floor used to penalise templates that cannot fight at all
# (zero org, zero attack, etc.) without dividing by zero.
_EPSILON = 1e-6

# TAOG 1.19: each frontline battalion shields one support company from
# excess indirect-fire damage (3:1 ratio in Paradox dev diaries).
_SHIELD_RATIO = 3.0


def support_shield_factor(stats: TemplateStats) -> float:
    """Penalty for support companies beyond the artillery-shielding ratio."""
    shielded = int(stats.line_battalions // _SHIELD_RATIO)
    excess = max(0, stats.total_support_companies - shielded)
    if excess == 0:
        return 1.0
    return 1.0 / (1.0 + 0.12 * excess)


def _attack_power(stats: TemplateStats, soft_weight: float = 0.7) -> float:
    """Weighted attack: a mix of soft and hard attack plus breakthrough.

    Default weighting assumes most enemies are infantry-class (soft) targets.
    Breakthrough enters at half the weight of soft-attack since it does not
    apply outside attack tactics.
    """
    return (
        soft_weight * stats.soft_attack
        + (1.0 - soft_weight) * stats.hard_attack
        + 0.5 * stats.breakthrough
    )


def offensive_score(
    stats: TemplateStats,
    org_floor: float = 15.0,
    defense_floor_per_width: float = 8.0,
) -> float:
    """Attack power per combat-width point, gated on org and defense.

    Templates below the org or defense floor get a proportional penalty so
    the optimizer prefers viable line-breakers over glass cannons. Defaults
    here are tuned to allow artillery-heavy infantry templates (org 10-15)
    while still penalising e.g. pure-artillery (org 10, no defense).
    """
    if stats.combat_width <= 0:
        return 0.0
    raw = _attack_power(stats) / stats.combat_width
    if stats.max_organisation < org_floor:
        raw *= stats.max_organisation / max(org_floor, _EPSILON)
    needed_defense = defense_floor_per_width * stats.combat_width
    if stats.defense < needed_defense:
        raw *= stats.defense / max(needed_defense, _EPSILON)
    return raw * support_shield_factor(stats)


def defensive_score(
    stats: TemplateStats,
    attack_floor_per_width: float = 1.5,
) -> float:
    """Defense * org per width, gated on having SOME attack power.

    A pure wall with zero attack is useless because it cannot counter
    a breakthrough. The attack floor scales with width so a width-40
    template needs proportionally more attack than a width-20 one.
    """
    if stats.combat_width <= 0:
        return 0.0
    raw = (stats.defense * stats.max_organisation) / stats.combat_width
    attack = _attack_power(stats)
    needed = attack_floor_per_width * stats.combat_width
    if attack < needed:
        raw *= attack / max(needed, _EPSILON)
    return raw * support_shield_factor(stats)


def support_score(
    stats: TemplateStats,
    power_floor_per_width: float = 2.0,
) -> float:
    """Combat power per IC for cheap garrison/support templates.

    A garrison must clear the power floor to be useful.
    """
    if stats.build_cost_ic <= 0 or stats.combat_width <= 0:
        return 0.0
    power = _attack_power(stats) + 0.3 * stats.defense
    needed = power_floor_per_width * stats.combat_width
    if power < needed:
        power *= power / max(needed, _EPSILON)
    return (power / stats.build_cost_ic) * support_shield_factor(stats)


def cost_efficient_score(stats: TemplateStats) -> float:
    """Total combat power per IC, no width focus."""
    if stats.build_cost_ic <= 0:
        return 0.0
    return (
        (_attack_power(stats) + 0.3 * stats.defense)
        / stats.build_cost_ic
        * support_shield_factor(stats)
    )


def space_marine_score(
    stats: TemplateStats,
    org_floor: float = 30.0,
    armor_floor: float = 30.0,
) -> float:
    """Hardness x armor x breakthrough per width, with tight org and armor floors.

    The space-marine role is the late-war heavy-armor showpiece: a division
    that cannot be pierced and cannot be reorganised off the line. Only
    rich + post-1940 cells field the equipment needed to clear both floors.
    Below either floor the score is scaled down proportionally so feasibly
    close templates still rank above zero.
    """
    if stats.combat_width <= 0:
        return 0.0
    raw = (
        stats.hardness
        * stats.armor_value
        * stats.breakthrough
        / stats.combat_width
    )
    if stats.max_organisation < org_floor:
        raw *= stats.max_organisation / max(org_floor, _EPSILON)
    if stats.armor_value < armor_floor:
        raw *= stats.armor_value / max(armor_floor, _EPSILON)
    return raw * support_shield_factor(stats)


def hq_command_score(stats: TemplateStats) -> float:
    """Army HQ templates: planning and support value over frontline combat."""
    support_count = stats.frontline_support_companies + stats.support_companies
    raw = (
        stats.max_organisation * 0.8
        + stats.defense * 0.15
        + stats.breakthrough * 0.05
        + support_count * 25.0
    )
    if stats.combat_width > 0:
        raw /= stats.combat_width
    if stats.build_cost_ic > 0:
        raw += 400.0 / stats.build_cost_ic
    return raw
