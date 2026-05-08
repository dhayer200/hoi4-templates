"""Tests for the terrain extractor."""

from __future__ import annotations

from hoi4_templates.parse.paradox import parse
from hoi4_templates.parse.terrain import extract_terrain

FIXTURE = """
categories = {
    forest = {
        color = { 89 199 85 }
        movement_cost = 1.5
        combat_width = 60
        combat_support_width = 30
        ai_terrain_importance_factor = 5.0
        match_value = 5
        sound_type = forest

        units = {
            attack = -0.15
        }

        enemy_army_bonus_air_superiority_factor = -0.1
        supply_flow_penalty_factor = 0.08
        truck_attrition_factor = 0.2
    }

    ocean = {
        naval_terrain = yes
        movement_cost = 1.0
        is_water = yes
    }

    mountain = {
        movement_cost = 2.0
        attrition = 0.3
        combat_width = 50
        combat_support_width = 25
        units = {
            attack = -0.5
        }
    }
}
"""


def test_terrain_basic_fields() -> None:
    terrains = extract_terrain(parse(FIXTURE))
    by_name = {t.name: t for t in terrains}
    assert set(by_name.keys()) == {"forest", "ocean", "mountain"}

    forest = by_name["forest"]
    assert forest.movement_cost == 1.5
    assert forest.combat_width == 60
    assert forest.combat_support_width == 30
    assert forest.unit_attack_mod == -0.15
    assert forest.sound_type == "forest"
    assert forest.supply_flow_penalty_factor == 0.08

    ocean = by_name["ocean"]
    assert ocean.is_water is True
    assert ocean.naval_terrain is True
    assert ocean.combat_width == 0  # not specified for ocean

    mountain = by_name["mountain"]
    assert mountain.attrition == 0.3
    assert mountain.unit_attack_mod == -0.5


def test_no_categories_returns_empty() -> None:
    assert extract_terrain(parse("foo = 1")) == []
