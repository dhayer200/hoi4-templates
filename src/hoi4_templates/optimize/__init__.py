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
from .matrix import MatrixRow, dump_matrix, run_matrix
from .objectives import (
    cost_efficient_score,
    defensive_score,
    offensive_score,
    space_marine_score,
    support_score,
)
from .roles import ROLES, Role, roles_for_cell

__all__ = [
    "MAX_LINE_BATTALIONS",
    "MAX_SUPPORT_COMPANIES",
    "ROLES",
    "CellResult",
    "MatrixRow",
    "Role",
    "attach_supports",
    "cost_efficient_score",
    "defensive_score",
    "dump_matrix",
    "enumerate_line_templates",
    "offensive_score",
    "optimize_cell",
    "roles_for_cell",
    "run_matrix",
    "space_marine_score",
    "support_score",
]
