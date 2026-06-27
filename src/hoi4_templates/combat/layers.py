"""Classify support battalions into TAOG 1.19 designer layers.

Thunder at the Gates splits division support into three layers:

  * frontline — engineer, recon, anti-tank, anti-air (category_front_line)
  * regimental — one slot for field guns, fire support, rocket batteries, …
  * backline — divisional artillery, logistics, hospitals, signal, …

Army HQ templates use dedicated hq_* sub_units and are handled separately.
"""

from __future__ import annotations

from hoi4_templates.parse.units import SubUnit

FRONTLINE_CATEGORY = "category_front_line"
REGIMENTAL_CATEGORY = "category_regimental_support_battalions"
DIVISIONAL_CATEGORY = "category_divisional_support_battalions"


def is_hq_unit(name: str, sub_unit: SubUnit | None = None) -> bool:
    return name.startswith("hq_") or (
        sub_unit is not None and sub_unit.allow_in_army_hq
    )


def support_layer(name: str, sub_unit: SubUnit | None = None) -> str | None:
    """Return 'frontline', 'regimental', 'backline', or None if not support."""
    if sub_unit is None:
        return None
    if sub_unit.combat_width > 0:
        return None
    if is_hq_unit(name, sub_unit):
        return None
    cats = set(sub_unit.categories)
    if "category_army" not in cats:
        return None
    if REGIMENTAL_CATEGORY in cats or sub_unit.regimental:
        return "regimental"
    if FRONTLINE_CATEGORY in cats:
        return "frontline"
    if DIVISIONAL_CATEGORY in cats or sub_unit.group == "support":
        return "backline"
    return None
