"""Run the naval task-force optimizer across the matrix."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path

from hoi4_templates.combat.ship import ShipStats, ship_stats
from hoi4_templates.optimize.matrix import WEALTH_IC_CAP
from hoi4_templates.optimize.navy_roles import NAVY_ROLES, NavyRole
from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit
from hoi4_templates.taxonomy import ERAS, REGIONS, Region

# Task-force IC budgets scale above single-division land caps.
_NAVY_IC_MULTIPLIER = {"poor": 3.0, "middle": 6.0, "rich": float("inf")}


def _navy_ic_cap(wealth: str) -> float:
    base = WEALTH_IC_CAP[wealth]
    mult = _NAVY_IC_MULTIPLIER[wealth]
    if base == float("inf"):
        return float("inf")
    return base * mult


@dataclass
class NavyMatrixRow:
    region: str
    era: str
    wealth: str
    role: str
    ic_cap: float
    winner: dict | None = field(default=None)


def _winner_dict(stats: ShipStats, role: NavyRole, score: float) -> dict:
    return {
        "ship_type": stats.ship_type,
        "count": stats.count,
        "score": score,
        "objective": role.objective.__name__,
        "stats": stats.as_dict(),
    }


def optimize_navy_cell(
    *,
    ship_pool: Iterable[str],
    sub_units: Mapping[str, SubUnit],
    equipment_for: Mapping[str, Equipment],
    objective,
    ic_cap: float,
    max_ships: int,
) -> tuple[ShipStats, float] | None:
    best: tuple[ShipStats, float] | None = None
    for name in ship_pool:
        ship = sub_units.get(name)
        if ship is None:
            continue
        for count in range(1, max_ships + 1):
            stats = ship_stats(ship, equipment_for, count=count)
            if stats is None or stats.build_cost_ic > ic_cap:
                break
            score = objective(stats)
            if best is None or score > best[1]:
                best = (stats, score)
    return best


def run_navy_matrix(
    *,
    sub_units: Mapping[str, SubUnit],
    equipment_by_era: Mapping[str, Mapping[str, Equipment]],
    regions: Iterable[Region] | None = None,
    eras: Iterable[str] | None = None,
    wealth_names: Iterable[str] | None = None,
    progress: bool = False,
) -> list[NavyMatrixRow]:
    regions_list = list(regions if regions is not None else REGIONS)
    eras_list = list(eras if eras is not None else ERAS)
    wealth_list = list(
        wealth_names if wealth_names is not None else ["poor", "middle", "rich"]
    )
    rows: list[NavyMatrixRow] = []
    for region in regions_list:
        for era in eras_list:
            equipment_for = equipment_by_era[era]
            for wealth in wealth_list:
                ic_cap = _navy_ic_cap(wealth)
                for role in NAVY_ROLES:
                    pool = tuple(n for n in role.ship_pool if n in sub_units)
                    if progress:
                        print(
                            f"  navy {region.name:18s} {era:9s} {wealth:6s} "
                            f"{role.name:14s} ic_cap={ic_cap}"
                        )
                    result = optimize_navy_cell(
                        ship_pool=pool,
                        sub_units=sub_units,
                        equipment_for=equipment_for,
                        objective=role.objective,
                        ic_cap=ic_cap,
                        max_ships=role.max_ships,
                    )
                    winner = (
                        _winner_dict(result[0], role, result[1]) if result else None
                    )
                    rows.append(
                        NavyMatrixRow(
                            region=region.name,
                            era=era,
                            wealth=wealth,
                            role=role.name,
                            ic_cap=ic_cap,
                            winner=winner,
                        )
                    )
    return rows


def dump_navy_matrix(rows: Iterable[NavyMatrixRow], out_path: Path) -> None:
    payload = []
    for row in rows:
        d = asdict(row)
        if d["ic_cap"] == float("inf"):
            d["ic_cap"] = None
        payload.append(d)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True))
