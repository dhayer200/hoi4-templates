"""Per-cell template optimizer.

Brute-force enumeration over feasible templates given combat width, tech,
and budget constraints, scored by a role-specific objective.
"""

from .cell import CellResult, optimize_cell
from .enumerate import (
    MAX_LINE_BATTALIONS,
    MAX_SUPPORT_COMPANIES,
    attach_supports,
    enumerate_line_templates,
)
from .objectives import (
    cost_efficient_score,
    defensive_score,
    offensive_score,
    support_score,
)

__all__ = [
    "MAX_LINE_BATTALIONS",
    "MAX_SUPPORT_COMPANIES",
    "CellResult",
    "attach_supports",
    "cost_efficient_score",
    "defensive_score",
    "enumerate_line_templates",
    "offensive_score",
    "optimize_cell",
    "support_score",
]
