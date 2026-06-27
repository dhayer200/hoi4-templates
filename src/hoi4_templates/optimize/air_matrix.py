"""Run the air-wing optimizer across the matrix."""

from __future__ import annotations

import json
import math
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path

from hoi4_templates.combat.air_wing import AirWingStats, wing_stats
from hoi4_templates.optimize.air_roles import AIR_ROLES, AirRole
from hoi4_templates.optimize.matrix import WEALTH_IC_CAP
from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit
from hoi4_templates.taxonomy import ERAS, REGIONS, Region


@dataclass
class AirMatrixRow:
    region: str
    era: str
    wealth: str
    role: str
    ic_cap: float
    winner: dict | None = field(default=None)


def _winner_dict(stats: AirWingStats, role: AirRole, score: float) -> dict:
    return {
        "wing_type": stats.wing_type,
        "plane_count": stats.plane_count,
        "score": score,
        "objective": role.objective.__name__,
        "stats": stats.as_dict(),
    }


def _wing_size_candidates(
    wing: SubUnit,
    equipment_for: Mapping[str, Equipment],
    ic_cap: float,
    *,
    carrier: bool,
) -> list[int]:
    from hoi4_templates.combat.air_wing import wing_equipment

    eq = wing_equipment(wing, equipment_for)
    if eq is None or not math.isfinite(eq.build_cost_ic) or eq.build_cost_ic <= 0:
        return []
    default = wing.carrier_air_wing_size if carrier else wing.land_air_wing_size
    default = default or 100
    max_planes = (
        default
        if math.isinf(ic_cap)
        else min(default, int(ic_cap // eq.build_cost_ic))
    )
    if max_planes <= 0:
        return []
    candidates = {max_planes, min(default, max_planes), 50, 20}
    return sorted(n for n in candidates if 0 < n <= max_planes)


def optimize_air_cell(
    *,
    wing_pool: Iterable[str],
    sub_units: Mapping[str, SubUnit],
    equipment_for: Mapping[str, Equipment],
    objective,
    ic_cap: float,
) -> tuple[AirWingStats, float] | None:
    best: tuple[AirWingStats, float] | None = None
    for name in wing_pool:
        wing = sub_units.get(name)
        if wing is None:
            continue
        for count in _wing_size_candidates(
            wing, equipment_for, ic_cap, carrier=name.startswith("cv_")
        ):
            stats = wing_stats(
                wing, equipment_for, plane_count=count, carrier=name.startswith("cv_")
            )
            if stats is None or stats.build_cost_ic > ic_cap:
                continue
            score = objective(stats)
            if best is None or score > best[1]:
                best = (stats, score)
    return best


def run_air_matrix(
    *,
    sub_units: Mapping[str, SubUnit],
    equipment_by_era: Mapping[str, Mapping[str, Equipment]],
    regions: Iterable[Region] | None = None,
    eras: Iterable[str] | None = None,
    wealth_names: Iterable[str] | None = None,
    progress: bool = False,
) -> list[AirMatrixRow]:
    regions_list = list(regions if regions is not None else REGIONS)
    eras_list = list(eras if eras is not None else ERAS)
    wealth_list = list(
        wealth_names if wealth_names is not None else ["poor", "middle", "rich"]
    )
    rows: list[AirMatrixRow] = []
    for region in regions_list:
        for era in eras_list:
            equipment_for = equipment_by_era[era]
            for wealth in wealth_list:
                ic_cap = WEALTH_IC_CAP[wealth]
                for role in AIR_ROLES:
                    pool = role.wing_pool_for(region.name)
                    pool = tuple(n for n in pool if n in sub_units)
                    if progress:
                        print(
                            f"  air {region.name:18s} {era:9s} {wealth:6s} "
                            f"{role.name:18s} ic_cap={ic_cap}"
                        )
                    result = optimize_air_cell(
                        wing_pool=pool,
                        sub_units=sub_units,
                        equipment_for=equipment_for,
                        objective=role.objective,
                        ic_cap=ic_cap,
                    )
                    winner = (
                        _winner_dict(result[0], role, result[1]) if result else None
                    )
                    rows.append(
                        AirMatrixRow(
                            region=region.name,
                            era=era,
                            wealth=wealth,
                            role=role.name,
                            ic_cap=ic_cap,
                            winner=winner,
                        )
                    )
    return rows


def dump_air_matrix(rows: Iterable[AirMatrixRow], out_path: Path) -> None:
    payload = []
    for row in rows:
        d = asdict(row)
        if d["ic_cap"] == float("inf"):
            d["ic_cap"] = None
        payload.append(d)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True))
