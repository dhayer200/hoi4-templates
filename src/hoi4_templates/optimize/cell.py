"""Top-level 'optimize one cell' orchestrator.

A cell is the tuple (region, era, wealth, role). The optimizer enumerates
every feasible line composition (skeleton) and every support subset, then
returns the (skeleton + supports) combination that scores highest under
the role's objective.

To stay fast we exploit the fact that support companies' stat contributions
are independent of the skeleton: precompute each support's contribution
dict once per cell, walk the skeletons (each cost ~one aggregate_stats
call), and for every subset sum the cached support increments on top of
the cached skeleton stats. This avoids re-walking the line list for each
(skeleton, support_subset) pair, which was the previous bottleneck.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from copy import copy
from dataclasses import dataclass
from itertools import combinations

from hoi4_templates.combat.template import (
    Template,
    TemplateStats,
    aggregate_stats,
    support_contribution,
)
from hoi4_templates.optimize.enumerate import (
    MAX_SUPPORT_COMPANIES,
    enumerate_line_templates,
)
from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit


@dataclass
class CellResult:
    template: Template
    stats: TemplateStats
    score: float


def optimize_cell(
    *,
    line_pool: Iterable[str],
    support_pool: Iterable[str],
    sub_units: Mapping[str, SubUnit],
    equipment_for: Mapping[str, Equipment],
    width_target: float,
    width_tolerance: float = 2.0,
    objective: Callable[[TemplateStats], float],
    max_per_type: Mapping[str, int] | None = None,
    min_per_type: Mapping[str, int] | None = None,
    ic_cap: float = float("inf"),
    max_supports: int = MAX_SUPPORT_COMPANIES,
) -> CellResult | None:
    """Search over all (line composition x support subset) combinations and
    return the best by `objective(stats)`.

    `min_per_type` requires at least N battalions of a given type (used by
    armor-led roles to insist on a tank floor). `ic_cap` discards any
    candidate whose build_cost_ic exceeds the budget (used by the wealth
    tier to bound poor / middle countries).

    Returns None if no candidate fits the constraints.
    """
    # Precompute each support's stat contribution once. Drop entries that
    # do not resolve to a parsed sub_unit so a typo or missing DLC support
    # just gets ignored.
    support_increments: list[tuple[str, dict[str, float]]] = []
    for name in support_pool:
        contrib = support_contribution(name, sub_units, equipment_for)
        if contrib is not None:
            support_increments.append((name, contrib))

    best: CellResult | None = None
    for skeleton in enumerate_line_templates(
        line_pool=line_pool,
        sub_units=sub_units,
        width_target=width_target,
        width_tolerance=width_tolerance,
        max_per_type=max_per_type,
        min_per_type=min_per_type,
    ):
        base = aggregate_stats(skeleton, sub_units, equipment_for)
        if base.build_cost_ic > ic_cap:
            # Skeleton alone is over budget; no support subset will save it.
            continue
        n = len(support_increments)
        for r in range(0, min(max_supports, n) + 1):
            for subset in combinations(range(n), r):
                stats = copy(base)
                support_names = []
                for i in subset:
                    name, c = support_increments[i]
                    stats.soft_attack += c["soft_attack"]
                    stats.hard_attack += c["hard_attack"]
                    stats.ap_attack += c["ap_attack"]
                    stats.air_attack += c["air_attack"]
                    stats.breakthrough += c["breakthrough"]
                    stats.defense += c["defense"]
                    stats.manpower += int(c["manpower"])
                    stats.build_cost_ic += c["build_cost_ic"]
                    support_names.append(name)
                stats.support_companies = r
                if stats.build_cost_ic > ic_cap:
                    continue
                score = objective(stats)
                if best is None or score > best.score:
                    template = Template(
                        name=skeleton.name,
                        line=list(skeleton.line),
                        support=support_names,
                    )
                    best = CellResult(template=template, stats=stats, score=score)
    return best
