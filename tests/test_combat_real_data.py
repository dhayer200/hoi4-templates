"""Integration tests against real HOI4 1.18 data.

These tests are skipped when HOI4_INSTALL is not set, so CI without the
game installed still passes. To run locally, point HOI4_INSTALL at your
Hearts of Iron IV directory (e.g. the one under your Steam library) and
then run pytest as usual.

The asserted numbers are derived from the equipment archetype stats parsed
from the install. They are NOT external wiki numbers, but they validate
that the model produces the expected result given the data we read.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from hoi4_templates.combat.equipment_set import equipment_for_era
from hoi4_templates.combat.template import (
    Template,
    TemplateLine,
    aggregate_stats,
)
from hoi4_templates.parse.equipment import parse_equipment_dir
from hoi4_templates.parse.units import parse_units_dir

HOI4_INSTALL = os.environ.get("HOI4_INSTALL")

requires_hoi4 = pytest.mark.skipif(
    not HOI4_INSTALL or not Path(HOI4_INSTALL).is_dir(),
    reason="HOI4_INSTALL env var not set or path missing",
)


@pytest.fixture(scope="module")
def install_path() -> Path:
    assert HOI4_INSTALL is not None
    return Path(HOI4_INSTALL)


@pytest.fixture(scope="module")
def sub_units(install_path: Path) -> dict:
    sus = parse_units_dir(install_path / "common" / "units")
    return {s.name: s for s in sus}


@pytest.fixture(scope="module")
def equipments(install_path: Path) -> list:
    return parse_equipment_dir(install_path / "common" / "units" / "equipment")


@pytest.fixture(scope="module")
def equipment_pre_1940(equipments: list) -> dict:
    return equipment_for_era(equipments, "pre_1940")


@pytest.fixture(scope="module")
def equipment_post_1940(equipments: list) -> dict:
    return equipment_for_era(equipments, "post_1940")


@requires_hoi4
def test_pre_1940_chooses_1939_infantry(equipment_pre_1940: dict) -> None:
    inf = equipment_pre_1940["infantry_equipment"]
    assert inf.name == "infantry_equipment_2"
    assert inf.year == 1939
    assert inf.soft_attack == 9
    assert inf.defense == 28
    assert inf.breakthrough == 4
    assert inf.build_cost_ic == 0.58


@requires_hoi4
def test_post_1940_chooses_1942_infantry(equipment_post_1940: dict) -> None:
    inf = equipment_post_1940["infantry_equipment"]
    assert inf.name == "infantry_equipment_3"
    assert inf.year == 1942
    assert inf.soft_attack == 12


@requires_hoi4
def test_seven_infantry_1939_aggregate_stats(
    sub_units: dict, equipment_pre_1940: dict
) -> None:
    """7 plain infantry, 1939 equipment, no support, no terrain, no tech.

    Expected per battalion (infantry_equipment_2): SA 9, HA 1.5, AP 5,
    DEF 28, BRK 4, IC 0.58 * 100 = 58.
    """
    template = Template(
        name="7-inf",
        line=[TemplateLine(sub_unit="infantry", count=7)],
    )
    stats = aggregate_stats(template, sub_units, equipment_pre_1940)

    assert stats.line_battalions == 7
    assert stats.combat_width == 14
    assert stats.soft_attack == 63
    assert stats.hard_attack == pytest.approx(10.5)
    assert stats.ap_attack == 35
    assert stats.defense == 196
    assert stats.breakthrough == 28
    assert stats.max_organisation == 60
    assert stats.max_strength == 175
    assert stats.manpower == 7000
    assert stats.build_cost_ic == pytest.approx(406.0)


@requires_hoi4
def test_seven_two_template_combat_width(
    sub_units: dict, equipment_pre_1940: dict
) -> None:
    """7 infantry plus 2 artillery_brigade: classic 7-2 width 20 template.

    Note: in the HOI4 sub_unit catalog, 'artillery' is the support company
    (no combat width) and 'artillery_brigade' is the line battalion (cw=3).
    """
    template = Template(
        name="7-2",
        line=[
            TemplateLine(sub_unit="infantry", count=7),
            TemplateLine(sub_unit="artillery_brigade", count=2),
        ],
    )
    stats = aggregate_stats(template, sub_units, equipment_pre_1940)
    assert stats.line_battalions == 9
    assert stats.combat_width == 20  # 7*2 + 2*3
    # Artillery has lower max_org than infantry, so the template's org floor drops.
    assert stats.max_organisation < 60
    # Soft attack should be substantially higher than pure 7-inf because of art.
    assert stats.soft_attack > 100


@requires_hoi4
def test_medium_armor_template_uses_default_equipment_design(
    sub_units: dict, equipment_pre_1940: dict
) -> None:
    """A 14 medium_armor template in 1939.

    medium_armor needs `medium_tank_chassis` as its equipment archetype.
    Two kinds of variants share that archetype: chassis-only research
    entries (medium_tank_chassis_X, no attack stats, not buildable) and
    pre-designed default tanks (medium_tank_equipment_X, full stats and
    buildable). The chooser prefers the buildable variant with attack
    stats, so we get medium_tank_equipment_1 in 1939: SA 19, HA 14,
    AP 61, DEF 5, BRK 36, hardness 0.9, armor 60.
    """
    template = Template(
        name="med-tank-14",
        line=[TemplateLine(sub_unit="medium_armor", count=14)],
    )
    stats = aggregate_stats(template, sub_units, equipment_pre_1940)
    assert stats.line_battalions == 14
    assert stats.combat_width == 28  # 14 * 2
    assert stats.soft_attack == 14 * 19
    assert stats.hard_attack == 14 * 14
    assert stats.ap_attack == 14 * 61
    assert stats.defense == 14 * 5
    assert stats.breakthrough == 14 * 36
    assert stats.armor_value == 60
    assert stats.hardness == pytest.approx(0.9)


@requires_hoi4
def test_post_1940_medium_armor_picks_1943_design(
    sub_units: dict, equipment_post_1940: dict
) -> None:
    """Post-1940 should reach medium_tank_equipment_3 (year 1943, SA 32)."""
    template = Template(
        name="med-tank-14-late",
        line=[TemplateLine(sub_unit="medium_armor", count=14)],
    )
    stats = aggregate_stats(template, sub_units, equipment_post_1940)
    assert stats.soft_attack == 14 * 32
    assert stats.armor_value == 90
