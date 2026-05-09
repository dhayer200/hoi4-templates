"""HOI4 1.18 land combat model.

Pure functions for template stat roll-up, support effects, terrain modifiers,
and tech bonuses.
"""

from .equipment_set import (
    ERA_POST_1940_CUTOFF,
    ERA_PRE_1940_CUTOFF,
    best_equipment_per_archetype,
    equipment_for_era,
)
from .template import Template, TemplateLine, TemplateStats, aggregate_stats

__all__ = [
    "ERA_POST_1940_CUTOFF",
    "ERA_PRE_1940_CUTOFF",
    "Template",
    "TemplateLine",
    "TemplateStats",
    "aggregate_stats",
    "best_equipment_per_archetype",
    "equipment_for_era",
]
