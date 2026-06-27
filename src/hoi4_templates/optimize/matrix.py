"""Run the per-cell optimizer across the full land-template matrix.

A `CellKey` is the tuple (region, era, wealth, role). `run_matrix` walks
every key whose role applies (see `roles_for_cell`), calls `optimize_cell`,
and returns a structured `MatrixRow` per key (the winner or `None` if no
template fit the constraints). `dump_matrix` writes the list as JSON
suitable for the cookbook renderer.

The two cell-level inputs not already captured by region / era / wealth:

  * `width_target`: derived from `weighted_combat_width(region, terrains)`.
    We aim a division at ~1/3 of the per-direction terrain combat width so
    three divisions stack cleanly in one battle, then clamp to [20, 30] so
    the search stays in HOI4's usable division-width band.
  * `ic_cap`: a wealth-tier budget ceiling. Poor and middle countries can
    only afford so much IC per division; rich countries are unbounded.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path

from hoi4_templates.combat.template import TemplateStats
from hoi4_templates.optimize.cell import CellResult, optimize_cell, optimize_hq_cell
from hoi4_templates.optimize.roles import Role, roles_for_cell
from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.terrain import Terrain
from hoi4_templates.parse.units import SubUnit
from hoi4_templates.taxonomy import (
    ERAS,
    REGIONS,
    WEALTH_TIERS,
    Region,
    weighted_combat_width,
)


def _available_in_era(
    name: str,
    sub_units: Mapping[str, SubUnit],
    equipment_for: Mapping[str, Equipment],
) -> bool:
    """A sub_unit is considered available iff every equipment archetype it
    needs has a buildable variant in the era. Sub_units missing from the
    parsed map are not available either."""
    su = sub_units.get(name)
    if su is None:
        return False
    return all(archetype in equipment_for for archetype in su.need)


# Wealth-tier IC budget per division. First-pass values calibrated against
# typical 1936 milfac counts (poor: <30 milfac, ~3 weeks build at 1 milfac;
# middle: 30-99, mass production; rich: unlimited).
WEALTH_IC_CAP: dict[str, float] = {
    "poor": 2500.0,
    "middle": 4500.0,
    "rich": float("inf"),
}

# Sanity clamps on the division-width target. Below 20 a division can't
# field a useful template; above 30 it overshoots most terrains.
MIN_WIDTH_TARGET = 20.0
MAX_WIDTH_TARGET = 30.0
WIDTH_TOLERANCE = 2.0
STACK_DIVISIONS_PER_BATTLE = 3


@dataclass
class MatrixRow:
    """One (region, era, wealth, role) cell result."""

    region: str
    era: str
    wealth: str
    role: str
    width_target: float
    ic_cap: float
    winner: dict | None = field(default=None)


def _width_target_for(region: Region, terrains: Mapping[str, Terrain]) -> float:
    raw = weighted_combat_width(region, terrains)
    if raw <= 0:
        return MIN_WIDTH_TARGET
    per_div = raw / STACK_DIVISIONS_PER_BATTLE
    return max(MIN_WIDTH_TARGET, min(MAX_WIDTH_TARGET, per_div))


def _winner_dict(result: CellResult, role: Role) -> dict:
    stats: TemplateStats = result.stats
    return {
        "score": result.score,
        "objective": role.objective.__name__,
        "line": [
            {"sub_unit": e.sub_unit, "count": e.count}
            for e in result.template.line
        ],
        "frontline_support": sorted(result.template.frontline_support),
        "regimental_support": result.template.regimental_support,
        "support": sorted(result.template.support),
        "stats": stats.as_dict(),
    }


def run_matrix(
    *,
    sub_units: Mapping[str, SubUnit],
    equipment_by_era: Mapping[str, Mapping[str, Equipment]],
    terrains: Mapping[str, Terrain],
    regions: Iterable[Region] | None = None,
    eras: Iterable[str] | None = None,
    wealth_names: Iterable[str] | None = None,
    progress: bool = False,
) -> list[MatrixRow]:
    """Walk every applicable cell and return one row per (region, era, wealth, role).

    `equipment_by_era` maps each era name to the chosen archetype -> Equipment
    table for that era (see `combat.equipment_set.equipment_for_era`).
    """
    regions_list = list(regions if regions is not None else REGIONS)
    eras_list = list(eras if eras is not None else ERAS)
    wealth_list = list(
        wealth_names if wealth_names is not None else [t.name for t in WEALTH_TIERS]
    )

    rows: list[MatrixRow] = []
    for region in regions_list:
        width_target = _width_target_for(region, terrains)
        for era in eras_list:
            equipment_for = equipment_by_era[era]
            for wealth in wealth_list:
                ic_cap = WEALTH_IC_CAP[wealth]
                for role in roles_for_cell(era, wealth):
                    line_pool = tuple(
                        n
                        for n in role.line_pool_for(era, wealth)
                        if _available_in_era(n, sub_units, equipment_for)
                    )
                    support_pool = tuple(
                        n
                        for n in role.support_pool
                        if _available_in_era(n, sub_units, equipment_for)
                    )
                    frontline_pool = tuple(
                        n
                        for n in role.frontline_support_pool
                        if _available_in_era(n, sub_units, equipment_for)
                    )
                    regimental_pool = tuple(
                        n
                        for n in role.regimental_support_pool
                        if _available_in_era(n, sub_units, equipment_for)
                    )
                    if progress:
                        print(
                            f"  {region.name:18s} {era:9s} {wealth:6s} "
                            f"{role.name:14s}  w={width_target:.1f} "
                            f"ic_cap={ic_cap}  "
                            f"|line|={len(line_pool)} "
                            f"|fl|={len(frontline_pool)} "
                            f"|reg|={len(regimental_pool)} "
                            f"|bl|={len(support_pool)}"
                        )
                    if role.name == "army_hq":
                        result = optimize_hq_cell(
                            line_pool=line_pool,
                            frontline_support_pool=frontline_pool,
                            sub_units=sub_units,
                            equipment_for=equipment_for,
                            objective=role.objective,
                            ic_cap=ic_cap,
                        )
                    else:
                        result = optimize_cell(
                            line_pool=line_pool,
                            frontline_support_pool=frontline_pool,
                            regimental_support_pool=regimental_pool,
                            support_pool=support_pool,
                            sub_units=sub_units,
                            equipment_for=equipment_for,
                            width_target=width_target,
                            width_tolerance=WIDTH_TOLERANCE,
                            objective=role.objective,
                            max_per_type=role.max_per_type or None,
                            min_per_type=role.min_per_type or None,
                            ic_cap=ic_cap,
                        )
                    rows.append(
                        MatrixRow(
                            region=region.name,
                            era=era,
                            wealth=wealth,
                            role=role.name,
                            width_target=width_target,
                            ic_cap=ic_cap,
                            winner=_winner_dict(result, role) if result else None,
                        )
                    )
    return rows


def dump_matrix(rows: Iterable[MatrixRow], out_path: Path) -> None:
    """Serialise a matrix run to JSON, sorted by (region, era, wealth, role)."""
    payload = []
    for row in rows:
        d = asdict(row)
        # Replace +inf with a JSON-friendly sentinel so downstream readers
        # don't have to handle Infinity.
        if d["ic_cap"] == float("inf"):
            d["ic_cap"] = None
        payload.append(d)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True))
