"""Top-level 'optimize one cell' orchestrator.

A cell is the tuple (region, era, wealth, role). For now the optimizer
takes the inputs that vary per cell (line pool, support pool, width
target, equipment_for, role objective) directly. Region- and wealth-
aware defaults move into a separate `taxonomy.py` in Phase 5.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass

from hoi4_templates.combat.template import (
    Template,
    TemplateStats,
    aggregate_stats,
)
from hoi4_templates.optimize.enumerate import (
    attach_supports,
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
) -> CellResult | None:
    """Search over all (line composition x support subset) combinations and
    return the best by `objective(stats)`.

    Returns None if no candidate fits the constraints.
    """
    best: CellResult | None = None
    for skeleton in enumerate_line_templates(
        line_pool=line_pool,
        sub_units=sub_units,
        width_target=width_target,
        width_tolerance=width_tolerance,
        max_per_type=max_per_type,
    ):
        for full in attach_supports(skeleton, support_pool):
            stats = aggregate_stats(full, sub_units, equipment_for)
            score = objective(stats)
            if best is None or score > best.score:
                best = CellResult(template=full, stats=stats, score=score)
    return best
