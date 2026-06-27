"""Pick the best equipment variant per archetype for a given year cutoff.

Each equipment archetype (infantry_equipment, artillery_equipment,
medium_tank_equipment, etc.) has multiple variants gated by year. The
combat model needs to know which variant a given era can field. We pick
the highest-year variant whose year is at or before the cutoff and which
is itself a buildable variant (not the archetype prototype).
"""

from __future__ import annotations

from collections.abc import Iterable

from hoi4_templates.parse.equipment import Equipment

# Era cutoffs are inclusive: pre-1940 means the country has finished any tech
# unlocked through year 1939; post-1940 means it can field anything in the
# game's tech tree.
ERA_PRE_1940_CUTOFF = 1939
ERA_POST_1940_CUTOFF = 1945


def _has_attack_stats(eq: Equipment) -> bool:
    """True if the equipment has any nonzero attack value.

    Used as a tiebreaker so that when an attack-bearing equipment and a
    chassis-only research entry share a year (e.g. medium_tank_equipment_3
    and medium_tank_chassis_3 both at 1943), the chooser prefers the
    one that actually contributes combat power.
    """
    return (
        eq.soft_attack > 0
        or eq.hard_attack > 0
        or eq.ap_attack > 0
        or eq.air_attack > 0
        or eq.air_ground_attack > 0
        or eq.strategic_bombing > 0
        or eq.naval_strike_attack > 0
        or eq.naval_dominance_factor > 0
        or eq.lg_armor_piercing > 0
    )


def best_equipment_per_archetype(
    equipments: Iterable[Equipment], year_cutoff: int
) -> dict[str, Equipment]:
    """Return archetype name -> best buildable variant <= year cutoff.

    Archetype prototypes (`is_archetype = yes`) and explicitly non-buildable
    entries are excluded. Among remaining variants, ranking is by year first
    and `has_attack_stats` as a deterministic tiebreaker.
    """
    by_arch: dict[str, list[Equipment]] = {}
    for eq in equipments:
        if eq.is_archetype:
            continue
        if not eq.archetype:
            continue
        if not eq.is_buildable:
            continue
        if eq.year and eq.year > year_cutoff:
            continue
        by_arch.setdefault(eq.archetype, []).append(eq)
    return {
        arch: max(variants, key=lambda e: (e.year, _has_attack_stats(e)))
        for arch, variants in by_arch.items()
    }


def equipment_for_era(
    equipments: Iterable[Equipment], era: str
) -> dict[str, Equipment]:
    """Era-keyed wrapper. era is 'pre_1940' or 'post_1940'."""
    if era == "pre_1940":
        return best_equipment_per_archetype(equipments, ERA_PRE_1940_CUTOFF)
    if era == "post_1940":
        return best_equipment_per_archetype(equipments, ERA_POST_1940_CUTOFF)
    raise ValueError(f"unknown era: {era!r}")
