"""Extract sub_unit (battalion / support) definitions from common/units/*.txt."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .paradox import Block, Value, parse_file

# Combat stat keys that HOI4 expresses as battalion-level multipliers.
_STAT_MODIFIER_KEYS = (
    "soft_attack",
    "hard_attack",
    "ap_attack",
    "air_attack",
    "breakthrough",
    "defense",
)


@dataclass
class SubUnit:
    name: str
    abbreviation: str = ""
    group: str = ""
    categories: list[str] = field(default_factory=list)
    type_tags: list[str] = field(default_factory=list)
    combat_width: float = 0.0
    max_strength: float = 0.0
    max_organisation: float = 0.0
    default_morale: float = 0.0
    manpower: int = 0
    training_time: int = 0
    suppression: float = 0.0
    weight: float = 0.0
    supply_consumption: float = 0.0
    need: dict[str, int] = field(default_factory=dict)
    stat_modifiers: dict[str, float] = field(default_factory=dict)
    regimental: bool = False
    allow_in_army_hq: bool = False
    land_air_wing_size: int = 0
    carrier_air_wing_size: int = 0
    active: bool | None = None
    source_file: str = ""


def _as_float(v: Value | None, default: float = 0.0) -> float:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    return default


def _as_int(v: Value | None, default: int = 0) -> int:
    if isinstance(v, bool):
        return default
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        return int(v)
    return default


def _as_str(v: Value | None, default: str = "") -> str:
    if isinstance(v, str):
        return v
    return default


def _as_str_list(v: Value | None) -> list[str]:
    if isinstance(v, list):
        return [str(item) for item in v]
    if isinstance(v, Block):
        # Some files write `categories = { cat1 cat2 }` which the parser sees
        # as a list, but defensively also accept a Block of bare keys.
        return [k for k, _ in v.items]
    return []


def _extract_sub_unit(name: str, block: Block, source_file: str) -> SubUnit:
    su = SubUnit(name=name, source_file=source_file)
    for key, val in block.items:
        match key:
            case "abbreviation":
                su.abbreviation = _as_str(val)
            case "group":
                su.group = _as_str(val)
            case "categories":
                su.categories = _as_str_list(val)
            case "type":
                su.type_tags = _as_str_list(val)
            case "combat_width":
                su.combat_width = _as_float(val)
            case "max_strength":
                su.max_strength = _as_float(val)
            case "max_organisation":
                su.max_organisation = _as_float(val)
            case "default_morale":
                su.default_morale = _as_float(val)
            case "manpower":
                su.manpower = _as_int(val)
            case "training_time":
                su.training_time = _as_int(val)
            case "suppression":
                su.suppression = _as_float(val)
            case "weight":
                su.weight = _as_float(val)
            case "supply_consumption":
                su.supply_consumption = _as_float(val)
            case "active":
                su.active = bool(val) if isinstance(val, bool) else None
            case "need":
                if isinstance(val, Block):
                    for k2, v2 in val.items:
                        su.need[k2] = _as_int(v2)
            case "regimental":
                su.regimental = bool(val) if isinstance(val, bool) else False
            case "allow_in_army_hq":
                su.allow_in_army_hq = bool(val) if isinstance(val, bool) else False
            case "land_air_wing_size":
                su.land_air_wing_size = _as_int(val)
            case "carrier_air_wing_size":
                su.carrier_air_wing_size = _as_int(val)
            case key if key in _STAT_MODIFIER_KEYS:
                su.stat_modifiers[key] = _as_float(val)
            case _:
                pass
    return su


def extract_sub_units(block: Block, source_file: str = "") -> list[SubUnit]:
    sub_units = block.get("sub_units")
    if not isinstance(sub_units, Block):
        return []
    out: list[SubUnit] = []
    for name, val in sub_units.items:
        if isinstance(val, Block):
            out.append(_extract_sub_unit(name, val, source_file))
    return out


def parse_units_file(path: Path) -> list[SubUnit]:
    return extract_sub_units(parse_file(path), source_file=path.name)


def parse_units_dir(units_dir: Path) -> list[SubUnit]:
    out: list[SubUnit] = []
    for txt in sorted(units_dir.glob("*.txt")):
        out.extend(parse_units_file(txt))
    return out
