"""Extract terrain category definitions from common/terrain/*.txt."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .paradox import Block, parse_file


@dataclass
class Terrain:
    name: str
    is_water: bool = False
    naval_terrain: bool = False
    movement_cost: float = 1.0
    attrition: float = 0.0
    combat_width: float = 0.0
    combat_support_width: float = 0.0
    ai_terrain_importance_factor: float = 0.0
    match_value: float = 0.0
    sound_type: str = ""
    enemy_army_bonus_air_superiority_factor: float = 0.0
    supply_flow_penalty_factor: float = 0.0
    truck_attrition_factor: float = 0.0

    # Combat modifiers in `units = { attack = X, movement = Y }`
    unit_attack_mod: float = 0.0
    unit_movement_mod: float = 0.0
    unit_defence_mod: float = 0.0


def _f(val: object, default: float = 0.0) -> float:
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return float(val)
    return default


def _b(val: object, default: bool = False) -> bool:
    return bool(val) if isinstance(val, bool) else default


def _s(val: object, default: str = "") -> str:
    return val if isinstance(val, str) else default


def _extract_terrain(name: str, block: Block) -> Terrain:
    t = Terrain(name=name)
    for key, val in block.items:
        match key:
            case "is_water":
                t.is_water = _b(val)
            case "naval_terrain":
                t.naval_terrain = _b(val)
            case "movement_cost":
                t.movement_cost = _f(val, default=1.0)
            case "attrition":
                t.attrition = _f(val)
            case "combat_width":
                t.combat_width = _f(val)
            case "combat_support_width":
                t.combat_support_width = _f(val)
            case "ai_terrain_importance_factor":
                t.ai_terrain_importance_factor = _f(val)
            case "match_value":
                t.match_value = _f(val)
            case "sound_type":
                t.sound_type = _s(val)
            case "enemy_army_bonus_air_superiority_factor":
                t.enemy_army_bonus_air_superiority_factor = _f(val)
            case "supply_flow_penalty_factor":
                t.supply_flow_penalty_factor = _f(val)
            case "truck_attrition_factor":
                t.truck_attrition_factor = _f(val)
            case "units":
                if isinstance(val, Block):
                    for k2, v2 in val.items:
                        if k2 == "attack":
                            t.unit_attack_mod = _f(v2)
                        elif k2 == "movement":
                            t.unit_movement_mod = _f(v2)
                        elif k2 == "defence":
                            t.unit_defence_mod = _f(v2)
            case _:
                pass
    return t


def extract_terrain(block: Block) -> list[Terrain]:
    categories = block.get("categories")
    if not isinstance(categories, Block):
        return []
    out: list[Terrain] = []
    for name, val in categories.items:
        if isinstance(val, Block):
            out.append(_extract_terrain(name, val))
    return out


def parse_terrain_file(path: Path) -> list[Terrain]:
    return extract_terrain(parse_file(path))


def parse_terrain_dir(terrain_dir: Path) -> list[Terrain]:
    out: list[Terrain] = []
    for txt in sorted(terrain_dir.glob("*.txt")):
        out.extend(parse_terrain_file(txt))
    return out
