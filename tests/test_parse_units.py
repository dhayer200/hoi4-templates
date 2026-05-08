"""Tests for the units extractor against an inline infantry-style fixture."""

from __future__ import annotations

from hoi4_templates.parse.paradox import parse
from hoi4_templates.parse.units import extract_sub_units

FIXTURE = """
sub_units = {

    infantry = {
        abbreviation = "INF"
        sprite = infantry
        priority = 600
        active = no

        type = {
            infantry
        }

        group = infantry

        categories = {
            category_front_line
            category_light_infantry
            category_all_infantry
            category_army
        }

        combat_width = 2

        max_strength = 25
        max_organisation = 60
        default_morale = 0.3
        manpower = 1000

        training_time = 90
        suppression = 1.5
        weight = 0.5

        supply_consumption = 0.06

        need = {
            infantry_equipment = 100
        }
    }
}
"""


def test_extract_infantry_battalion() -> None:
    sub_units = extract_sub_units(parse(FIXTURE), source_file="test.txt")
    assert len(sub_units) == 1
    inf = sub_units[0]
    assert inf.name == "infantry"
    assert inf.abbreviation == "INF"
    assert inf.group == "infantry"
    assert inf.combat_width == 2
    assert inf.max_strength == 25
    assert inf.max_organisation == 60
    assert inf.default_morale == 0.3
    assert inf.manpower == 1000
    assert inf.training_time == 90
    assert inf.suppression == 1.5
    assert inf.weight == 0.5
    assert inf.supply_consumption == 0.06
    assert inf.need == {"infantry_equipment": 100}
    assert inf.active is False
    assert "category_front_line" in inf.categories
    assert "category_light_infantry" in inf.categories
    assert inf.type_tags == ["infantry"]
    assert inf.source_file == "test.txt"


def test_no_sub_units_block_returns_empty() -> None:
    sub_units = extract_sub_units(parse("unrelated = 1"))
    assert sub_units == []
