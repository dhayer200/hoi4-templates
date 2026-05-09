"""HOI4 1.18 land combat model.

Pure functions for template stat roll-up, support effects, terrain modifiers,
and tech bonuses.
"""

from .template import Template, TemplateLine, TemplateStats, aggregate_stats

__all__ = [
    "Template",
    "TemplateLine",
    "TemplateStats",
    "aggregate_stats",
]
