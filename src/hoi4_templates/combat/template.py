"""Division template data model and stats roll-up.

A template is an ordered list of line battalions (each a sub_unit name plus
a count) and an unordered list of support companies. We compute aggregate
combat stats by summing per-battalion contributions, then applying the rules
that are not pure sums (org takes the minimum across battalions, hardness is
a strength-weighted average, etc.).

This file is the math centerpiece. Terrain modifiers and tech bonuses live
in sibling modules and are applied as separate steps.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit


@dataclass
class TemplateLine:
    """A line battalion entry in a template: sub_unit name + count."""

    sub_unit: str
    count: int = 1


@dataclass
class Template:
    """A division template.

    `line` is frontline battalions (max 25 per Paradox rules).
    `frontline_support` is the TAOG frontline-support layer (engineer, AT, …).
    `regimental_support` is the single regimental slot (field guns, …).
    `support` is backline / divisional support (artillery, logistics, …).
    """

    name: str
    line: list[TemplateLine] = field(default_factory=list)
    frontline_support: list[str] = field(default_factory=list)
    regimental_support: str | None = None
    support: list[str] = field(default_factory=list)


@dataclass
class TemplateStats:
    """Aggregate stats for a template under a fixed equipment choice.

    Sum-style stats: combat_width, soft_attack, hard_attack, ap_attack,
    breakthrough, defense, manpower, max_strength, build_cost_ic.
    Strength-weighted across line battalions: max_organisation, hardness,
    armor_value (heavy battalions dominate). Support companies do not
    enter the org / hardness / armor averages.
    """

    combat_width: float = 0.0
    soft_attack: float = 0.0
    hard_attack: float = 0.0
    ap_attack: float = 0.0
    air_attack: float = 0.0
    breakthrough: float = 0.0
    defense: float = 0.0
    armor_value: float = 0.0
    hardness: float = 0.0
    max_organisation: float = 0.0
    max_strength: float = 0.0
    manpower: int = 0
    build_cost_ic: float = 0.0
    line_battalions: int = 0
    frontline_support_companies: int = 0
    regimental_support_companies: int = 0
    support_companies: int = 0

    @property
    def total_support_companies(self) -> int:
        return (
            self.frontline_support_companies
            + self.regimental_support_companies
            + self.support_companies
        )

    def as_dict(self) -> dict[str, float]:
        return {
            "combat_width": self.combat_width,
            "soft_attack": self.soft_attack,
            "hard_attack": self.hard_attack,
            "ap_attack": self.ap_attack,
            "air_attack": self.air_attack,
            "breakthrough": self.breakthrough,
            "defense": self.defense,
            "armor_value": self.armor_value,
            "hardness": self.hardness,
            "max_organisation": self.max_organisation,
            "max_strength": self.max_strength,
            "manpower": float(self.manpower),
            "build_cost_ic": self.build_cost_ic,
            "line_battalions": float(self.line_battalions),
            "frontline_support_companies": float(self.frontline_support_companies),
            "regimental_support_companies": float(self.regimental_support_companies),
            "support_companies": float(self.support_companies),
            "total_support_companies": float(self.total_support_companies),
        }


def _battalion_combat_contribution(
    sub_unit: SubUnit,
    equipment_for: Mapping[str, Equipment],
) -> dict[str, float]:
    """Return one battalion's contribution to template combat stats.

    `equipment_for[archetype]` is the chosen variant of that equipment archetype.
    If a battalion needs `infantry_equipment = 100` and the chosen variant is
    infantry_equipment_2, its soft_attack, defense, etc. come from _2.

    Battalion-level cost is summed across all needed equipments using the
    archetype's `build_cost_ic` weighted by the need quantity.
    """
    sa = ha = apa = aa = brk = defn = 0.0
    armor = hardness = 0.0
    cost = 0.0
    for archetype, qty in sub_unit.need.items():
        eq = equipment_for.get(archetype)
        if eq is None:
            continue
        sa += eq.soft_attack
        ha += eq.hard_attack
        apa += eq.ap_attack
        aa += eq.air_attack
        brk += eq.breakthrough
        defn += eq.defense
        # For armor/hardness we take the heaviest equipment on the battalion
        # (a mech inf battalion gets its hardness from the mechanized chassis,
        # not its rifles). The wiki uses the same dominant-equipment rule.
        if eq.armor_value > armor:
            armor = eq.armor_value
        if eq.hardness > hardness:
            hardness = eq.hardness
        cost += eq.build_cost_ic * qty
    result = {
        "soft_attack": sa,
        "hard_attack": ha,
        "ap_attack": apa,
        "air_attack": aa,
        "breakthrough": brk,
        "defense": defn,
        "armor_value": armor,
        "hardness": hardness,
        "build_cost_ic": cost,
    }
    for stat in (
        "soft_attack",
        "hard_attack",
        "ap_attack",
        "air_attack",
        "breakthrough",
        "defense",
    ):
        mod = sub_unit.stat_modifiers.get(stat, 0.0)
        if mod != 0.0:
            result[stat] *= 1.0 + mod
    return result


def support_contribution(
    support_name: str,
    sub_units: Mapping[str, SubUnit],
    equipment_for: Mapping[str, Equipment],
) -> dict[str, float] | None:
    """Return a single support company's stat increments, or None.

    Used by the optimizer to precompute each support's contribution once
    per cell instead of recomputing inside aggregate_stats for every
    (skeleton, support_subset) pair. Keys mirror the fields aggregate_stats
    bumps in its support loop: soft_attack, hard_attack, ap_attack,
    air_attack, breakthrough, defense, manpower, build_cost_ic.
    """
    su = sub_units.get(support_name)
    if su is None:
        return None
    contrib = _battalion_combat_contribution(su, equipment_for)
    return {
        "soft_attack": contrib["soft_attack"],
        "hard_attack": contrib["hard_attack"],
        "ap_attack": contrib["ap_attack"],
        "air_attack": contrib["air_attack"],
        "breakthrough": contrib["breakthrough"],
        "defense": contrib["defense"],
        "manpower": float(su.manpower),
        "build_cost_ic": contrib["build_cost_ic"],
    }


def _apply_support(
    stats: TemplateStats,
    support_name: str,
    sub_units: Mapping[str, SubUnit],
    equipment_for: Mapping[str, Equipment],
    *,
    layer: str,
) -> None:
    su = sub_units.get(support_name)
    if su is None:
        return
    contrib = _battalion_combat_contribution(su, equipment_for)
    stats.soft_attack += contrib["soft_attack"]
    stats.hard_attack += contrib["hard_attack"]
    stats.ap_attack += contrib["ap_attack"]
    stats.air_attack += contrib["air_attack"]
    stats.breakthrough += contrib["breakthrough"]
    stats.defense += contrib["defense"]
    stats.manpower += su.manpower
    stats.build_cost_ic += contrib["build_cost_ic"]
    if layer == "frontline":
        stats.frontline_support_companies += 1
    elif layer == "regimental":
        stats.regimental_support_companies += 1
    else:
        stats.support_companies += 1


def aggregate_stats(
    template: Template,
    sub_units: Mapping[str, SubUnit],
    equipment_for: Mapping[str, Equipment],
) -> TemplateStats:
    """Roll up a template into TemplateStats given a fixed equipment choice.

    `sub_units` is name -> SubUnit. `equipment_for` is archetype -> chosen
    Equipment variant for that archetype. Missing entries in either map are
    treated as zero contribution (so a typo or missing equipment does not
    crash, but the result will be wrong).

    Notes on combination rules:
      * combat_width sums across line battalions (support add 0 width).
      * soft_attack, hard_attack, ap_attack, air_attack, breakthrough,
        defense, manpower, max_strength, build_cost_ic sum.
      * max_organisation, armor_value, hardness are strength-weighted
        averages across line battalions: each battalion contributes its
        value weighted by its max_strength. Support companies do not
        enter these averages. This matches HOI4's per-division org rule
        more closely than a simple min and lets brigade-type line units
        (raw org 0) participate in templates without zeroing out org.
    """
    stats = TemplateStats()
    weighted_org = 0.0
    weighted_armor = 0.0
    weighted_hardness = 0.0
    strength_total = 0.0

    for entry in template.line:
        su = sub_units.get(entry.sub_unit)
        if su is None or entry.count <= 0:
            continue
        contrib = _battalion_combat_contribution(su, equipment_for)
        stats.combat_width += su.combat_width * entry.count
        stats.soft_attack += contrib["soft_attack"] * entry.count
        stats.hard_attack += contrib["hard_attack"] * entry.count
        stats.ap_attack += contrib["ap_attack"] * entry.count
        stats.air_attack += contrib["air_attack"] * entry.count
        stats.breakthrough += contrib["breakthrough"] * entry.count
        stats.defense += contrib["defense"] * entry.count
        stats.max_strength += su.max_strength * entry.count
        stats.manpower += su.manpower * entry.count
        stats.build_cost_ic += contrib["build_cost_ic"] * entry.count
        stats.line_battalions += entry.count

        strength = su.max_strength * entry.count
        weighted_org += su.max_organisation * strength
        weighted_armor += contrib["armor_value"] * strength
        weighted_hardness += contrib["hardness"] * strength
        strength_total += strength

    for support_name in template.frontline_support:
        _apply_support(stats, support_name, sub_units, equipment_for, layer="frontline")
    if template.regimental_support:
        _apply_support(
            stats,
            template.regimental_support,
            sub_units,
            equipment_for,
            layer="regimental",
        )
    for support_name in template.support:
        _apply_support(stats, support_name, sub_units, equipment_for, layer="backline")

    if strength_total > 0:
        stats.max_organisation = weighted_org / strength_total
        stats.armor_value = weighted_armor / strength_total
        stats.hardness = weighted_hardness / strength_total
    return stats
