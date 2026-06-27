"""Extract equipment archetypes and variants from common/units/equipment/*.txt.

Resolves archetype inheritance: a non-archetype equipment that omits a stat
inherits the value from its archetype. Parent chains exist in the data files
but express visual or tech-tree relationships, not stat inheritance, so we
ignore them here.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .paradox import Block, Value, parse_file


@dataclass
class Equipment:
    name: str
    year: int = 0
    equipment_type: str = ""
    archetype: str = ""
    is_archetype: bool = False
    parent: str = ""
    group_by: str = ""
    active: bool = False
    is_buildable: bool = True
    priority: int = 0
    visual_level: int = 0

    # Combat stats
    reliability: float = 0.0
    maximum_speed: float = 0.0
    defense: float = 0.0
    breakthrough: float = 0.0
    hardness: float = 0.0
    armor_value: float = 0.0
    soft_attack: float = 0.0
    hard_attack: float = 0.0
    ap_attack: float = 0.0
    air_attack: float = 0.0

    # Air combat (planes)
    air_agility: float = 0.0
    air_defence: float = 0.0
    air_ground_attack: float = 0.0
    air_superiority: float = 0.0
    air_range: float = 0.0
    naval_strike_attack: float = 0.0
    naval_strike_targetting: float = 0.0
    strategic_bombing: float = 0.0

    # Naval combat (hulls)
    naval_dominance_factor: float = 0.0
    lg_armor_piercing: float = 0.0
    hg_armor_piercing: float = 0.0
    anti_air_attack: float = 0.0
    sub_visibility: float = 0.0
    surface_visibility: float = 0.0
    naval_speed: float = 0.0
    naval_range: float = 0.0

    # Economic
    build_cost_ic: float = 0.0
    resources: dict[str, int] = field(default_factory=dict)
    lend_lease_cost: float = 0.0

    source_file: str = ""


_KNOWN_KEYS: set[str] = {
    "year",
    "type",
    "archetype",
    "is_archetype",
    "parent",
    "group_by",
    "active",
    "is_buildable",
    "priority",
    "visual_level",
    "reliability",
    "maximum_speed",
    "defense",
    "breakthrough",
    "hardness",
    "armor_value",
    "soft_attack",
    "hard_attack",
    "ap_attack",
    "air_attack",
    "air_agility",
    "air_defence",
    "air_ground_attack",
    "air_superiority",
    "air_range",
    "naval_strike_attack",
    "naval_strike_targetting",
    "strategic_bombing",
    "naval_dominance_factor",
    "lg_armor_piercing",
    "hg_armor_piercing",
    "anti_air_attack",
    "sub_visibility",
    "surface_visibility",
    "naval_speed",
    "naval_range",
    "build_cost_ic",
    "resources",
    "lend_lease_cost",
}

# Identity fields that should NOT be inherited from the archetype during merge.
# A variant of `infantry_equipment` is itself not an archetype, has its own
# archetype pointer, and has its own (or no) parent. `is_buildable` belongs
# here too: archetypes are commonly marked is_buildable = no (you cannot
# produce raw `infantry_equipment`), but their variants are buildable unless
# they themselves opt out (chassis-only research entries do).
_NON_INHERITABLE: frozenset[str] = frozenset(
    {"is_archetype", "archetype", "parent", "is_buildable"}
)


def _flatten(block: Block) -> dict[str, Value]:
    """Pull the keys we care about into a plain dict, last-write-wins."""
    out: dict[str, Value] = {}
    for key, val in block.items:
        if key in _KNOWN_KEYS:
            out[key] = val
    return out


def _coerce(raw: Any, default: Any) -> Any:
    """Coerce a raw Paradox value to the same type as `default`."""
    if raw is None:
        return default
    if isinstance(default, bool):
        return bool(raw) if isinstance(raw, bool) else default
    if isinstance(default, int) and not isinstance(default, bool):
        if isinstance(raw, (int, float)) and not isinstance(raw, bool):
            return int(raw)
        return default
    if isinstance(default, float):
        if isinstance(raw, (int, float)) and not isinstance(raw, bool):
            val = float(raw)
            return val if math.isfinite(val) else default
        return default
    if isinstance(default, str):
        return str(raw) if isinstance(raw, str) else default
    return default


def _build_equipment(
    name: str, raw: dict[str, Value], source_file: str
) -> Equipment:
    eq = Equipment(name=name, source_file=source_file)
    eq.year = _coerce(raw.get("year"), eq.year)
    eq.equipment_type = _coerce(raw.get("type"), eq.equipment_type)
    eq.archetype = _coerce(raw.get("archetype"), eq.archetype)
    eq.is_archetype = _coerce(raw.get("is_archetype"), eq.is_archetype)
    eq.parent = _coerce(raw.get("parent"), eq.parent)
    eq.group_by = _coerce(raw.get("group_by"), eq.group_by)
    eq.active = _coerce(raw.get("active"), eq.active)
    eq.is_buildable = _coerce(raw.get("is_buildable"), eq.is_buildable)
    eq.priority = _coerce(raw.get("priority"), eq.priority)
    eq.visual_level = _coerce(raw.get("visual_level"), eq.visual_level)
    eq.reliability = _coerce(raw.get("reliability"), eq.reliability)
    eq.maximum_speed = _coerce(raw.get("maximum_speed"), eq.maximum_speed)
    eq.defense = _coerce(raw.get("defense"), eq.defense)
    eq.breakthrough = _coerce(raw.get("breakthrough"), eq.breakthrough)
    eq.hardness = _coerce(raw.get("hardness"), eq.hardness)
    eq.armor_value = _coerce(raw.get("armor_value"), eq.armor_value)
    eq.soft_attack = _coerce(raw.get("soft_attack"), eq.soft_attack)
    eq.hard_attack = _coerce(raw.get("hard_attack"), eq.hard_attack)
    eq.ap_attack = _coerce(raw.get("ap_attack"), eq.ap_attack)
    eq.air_attack = _coerce(raw.get("air_attack"), eq.air_attack)
    eq.air_agility = _coerce(raw.get("air_agility"), eq.air_agility)
    eq.air_defence = _coerce(raw.get("air_defence"), eq.air_defence)
    eq.air_ground_attack = _coerce(raw.get("air_ground_attack"), eq.air_ground_attack)
    eq.air_superiority = _coerce(raw.get("air_superiority"), eq.air_superiority)
    eq.air_range = _coerce(raw.get("air_range"), eq.air_range)
    eq.naval_strike_attack = _coerce(
        raw.get("naval_strike_attack"), eq.naval_strike_attack
    )
    eq.naval_strike_targetting = _coerce(
        raw.get("naval_strike_targetting"), eq.naval_strike_targetting
    )
    eq.strategic_bombing = _coerce(raw.get("strategic_bombing"), eq.strategic_bombing)
    eq.naval_dominance_factor = _coerce(
        raw.get("naval_dominance_factor"), eq.naval_dominance_factor
    )
    eq.lg_armor_piercing = _coerce(raw.get("lg_armor_piercing"), eq.lg_armor_piercing)
    eq.hg_armor_piercing = _coerce(raw.get("hg_armor_piercing"), eq.hg_armor_piercing)
    eq.anti_air_attack = _coerce(raw.get("anti_air_attack"), eq.anti_air_attack)
    eq.sub_visibility = _coerce(raw.get("sub_visibility"), eq.sub_visibility)
    eq.surface_visibility = _coerce(
        raw.get("surface_visibility"), eq.surface_visibility
    )
    eq.naval_speed = _coerce(raw.get("naval_speed"), eq.naval_speed)
    eq.naval_range = _coerce(raw.get("naval_range"), eq.naval_range)
    eq.build_cost_ic = _coerce(raw.get("build_cost_ic"), eq.build_cost_ic)
    eq.lend_lease_cost = _coerce(raw.get("lend_lease_cost"), eq.lend_lease_cost)
    resources = raw.get("resources")
    if isinstance(resources, Block):
        for k, v in resources.items:
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                eq.resources[k] = int(v)
    return eq


def extract_equipments(block: Block, source_file: str = "") -> list[Equipment]:
    """Pull every equipment entry out of an `equipments = { ... }` block.

    Stat inheritance: when an entry has `archetype = X`, missing keys are
    filled from X (if X also lives in this same file).
    """
    equipments = block.get("equipments")
    if not isinstance(equipments, Block):
        return []

    raw_by_name: dict[str, dict[str, Value]] = {}
    for name, val in equipments.items:
        if isinstance(val, Block):
            raw_by_name[name] = _flatten(val)

    out: list[Equipment] = []
    for name, raw in raw_by_name.items():
        archetype_name = raw.get("archetype")
        if (
            isinstance(archetype_name, str)
            and archetype_name in raw_by_name
            and archetype_name != name
        ):
            merged: dict[str, Value] = {
                k: v
                for k, v in raw_by_name[archetype_name].items()
                if k not in _NON_INHERITABLE
            }
            merged.update(raw)
        else:
            merged = raw
        out.append(_build_equipment(name, merged, source_file))
    return out


def parse_equipment_file(path: Path) -> list[Equipment]:
    return extract_equipments(parse_file(path), source_file=path.name)


def parse_equipment_dir(equipment_dir: Path) -> list[Equipment]:
    """Parse every *.txt directly under equipment_dir (skips the modules tree)."""
    out: list[Equipment] = []
    for txt in sorted(equipment_dir.glob("*.txt")):
        out.extend(parse_equipment_file(txt))
    return out
