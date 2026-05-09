"""Tests for the technologies extractor."""

from __future__ import annotations

from hoi4_templates.parse.paradox import parse
from hoi4_templates.parse.technologies import extract_technologies

FIXTURE = """
technologies = {

    @1918 = 0
    @1936 = 2
    @1939 = 6

    infantry_weapons = {

        enable_equipments = {
            infantry_equipment_0
        }

        enable_equipment_modules = {
            tank_heavy_machine_gun
            secondary_turret_hmg
        }

        enable_subunits = {
            infantry
        }

        path = {
            leads_to_tech = infantry_weapons1
            research_cost_coeff = 1
        }

        research_cost = 1.5
        start_year = 1918
        folder = {
            name = infantry_folder
            position = { x = 0 y = -1 }
        }

        categories = {
            infantry_weapons
        }
    }

    infantry_weapons1 = {
        enable_equipments = {
            infantry_equipment_1
        }
        research_cost = 1.5
        start_year = 1936
        folder = {
            name = infantry_folder
        }
        categories = {
            infantry_weapons
        }
    }
}
"""


def test_two_techs_extracted_with_correct_fields() -> None:
    techs = extract_technologies(parse(FIXTURE), source_file="t.txt")
    by_name = {t.name: t for t in techs}
    assert set(by_name.keys()) == {"infantry_weapons", "infantry_weapons1"}

    iw = by_name["infantry_weapons"]
    assert iw.start_year == 1918
    assert iw.research_cost == 1.5
    assert iw.folder == "infantry_folder"
    assert iw.categories == ["infantry_weapons"]
    assert iw.enable_subunits == ["infantry"]
    assert iw.enable_equipments == ["infantry_equipment_0"]
    assert iw.enable_equipment_modules == [
        "tank_heavy_machine_gun",
        "secondary_turret_hmg",
    ]
    assert iw.leads_to == ["infantry_weapons1"]

    iw1 = by_name["infantry_weapons1"]
    assert iw1.start_year == 1936
    assert iw1.enable_equipments == ["infantry_equipment_1"]


def test_variable_definitions_are_skipped() -> None:
    techs = extract_technologies(parse(FIXTURE))
    names = {t.name for t in techs}
    assert "@1918" not in names
    assert "@1936" not in names


MIXED_CONTENT_FIXTURE = """
technologies = {
    rocket_interceptor_techs = {
        enable_equipments = {
            limit = {
                NOT = { has_dlc = "By Blood Alone" }
            }
            rocket_interceptor_equipment_1
        }
        start_year = 1944
    }
}
"""


def test_enable_equipments_with_mixed_content() -> None:
    techs = extract_technologies(parse(MIXED_CONTENT_FIXTURE))
    assert len(techs) == 1
    rt = techs[0]
    assert rt.start_year == 1944
    # The bare equipment name should be picked up even when a `limit { }`
    # block sits next to it inside enable_equipments.
    assert "rocket_interceptor_equipment_1" in rt.enable_equipments
