"""Tests for the equipment extractor, including archetype inheritance."""

from __future__ import annotations

from hoi4_templates.parse.equipment import extract_equipments
from hoi4_templates.parse.paradox import parse

FIXTURE = """
equipments = {
    infantry_equipment = {
        year = 1936
        is_archetype = yes
        is_buildable = no
        type = infantry
        group_by = archetype
        active = yes

        reliability = 0.9
        maximum_speed = 4

        defense = 20
        breakthrough = 2
        hardness = 0
        armor_value = 0

        soft_attack = 3
        hard_attack = 0.5
        ap_attack = 1
        air_attack = 0

        lend_lease_cost = 1

        build_cost_ic = 0.43
        resources = {
            steel = 2
        }
    }

    infantry_equipment_1 = {
        year = 1936
        archetype = infantry_equipment
        priority = 10
        visual_level = 1

        defense = 22
        breakthrough = 3
        soft_attack = 6
        hard_attack = 1
        ap_attack = 4
        build_cost_ic = 0.50
    }
}
"""


def test_archetype_extracted_with_full_stats() -> None:
    equipments = extract_equipments(parse(FIXTURE), source_file="t.txt")
    by_name = {e.name: e for e in equipments}
    arch = by_name["infantry_equipment"]
    assert arch.is_archetype is True
    assert arch.equipment_type == "infantry"
    assert arch.year == 1936
    assert arch.defense == 20
    assert arch.soft_attack == 3
    assert arch.build_cost_ic == 0.43
    assert arch.resources == {"steel": 2}
    assert arch.is_buildable is False
    assert arch.active is True


def test_variant_inherits_unset_fields_from_archetype() -> None:
    equipments = extract_equipments(parse(FIXTURE), source_file="t.txt")
    by_name = {e.name: e for e in equipments}
    var = by_name["infantry_equipment_1"]

    # Overridden fields take the variant's value
    assert var.defense == 22
    assert var.soft_attack == 6
    assert var.hard_attack == 1
    assert var.ap_attack == 4
    assert var.build_cost_ic == 0.50

    # Unset fields fall back to archetype
    assert var.equipment_type == "infantry"
    assert var.reliability == 0.9
    assert var.maximum_speed == 4
    assert var.hardness == 0
    assert var.armor_value == 0
    assert var.air_attack == 0
    assert var.lend_lease_cost == 1
    assert var.resources == {"steel": 2}

    # Variant-only fields kept
    assert var.priority == 10
    assert var.visual_level == 1
    assert var.year == 1936
    assert var.archetype == "infantry_equipment"

    # Identity fields are NOT inherited from archetype
    assert var.is_archetype is False


def test_no_equipments_block_returns_empty() -> None:
    assert extract_equipments(parse("unrelated = 1")) == []
