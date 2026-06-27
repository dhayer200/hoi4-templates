"""Tests for the template stats roll-up.

We use small inline fixtures so the test does not need an HOI4 install.
The fixtures are simplified versions of the real game data: an infantry
battalion with one equipment archetype, an artillery battalion that needs
both infantry equipment and artillery equipment, and a single support
company. Expected sums are computed by hand in each test.
"""

from __future__ import annotations

import pytest

from hoi4_templates.combat.template import (
    Template,
    TemplateLine,
    aggregate_stats,
    support_contribution,
)
from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit


def _infantry_equipment() -> Equipment:
    return Equipment(
        name="infantry_equipment_1",
        equipment_type="infantry",
        archetype="infantry_equipment",
        year=1936,
        soft_attack=6,
        hard_attack=1,
        ap_attack=4,
        defense=22,
        breakthrough=3,
        build_cost_ic=0.5,
        reliability=0.9,
        maximum_speed=4,
    )


def _artillery_equipment() -> Equipment:
    return Equipment(
        name="artillery_equipment_1",
        equipment_type="artillery",
        archetype="artillery_equipment",
        year=1936,
        soft_attack=25,
        hard_attack=2,
        ap_attack=10,
        defense=2,
        breakthrough=2,
        build_cost_ic=6.0,
    )


def _infantry_battalion() -> SubUnit:
    return SubUnit(
        name="infantry",
        group="infantry",
        combat_width=2,
        max_strength=25,
        max_organisation=60,
        manpower=1000,
        need={"infantry_equipment": 100},
    )


def _artillery_battalion() -> SubUnit:
    return SubUnit(
        name="artillery",
        group="infantry",
        combat_width=3,
        max_strength=20,
        max_organisation=10,
        manpower=500,
        need={"infantry_equipment": 50, "artillery_equipment": 36},
    )


def _engineer_support() -> SubUnit:
    return SubUnit(
        name="engineer",
        group="support",
        combat_width=0,
        max_strength=8,
        max_organisation=0,
        manpower=300,
        need={"infantry_equipment": 30},
    )


def _equipment_for() -> dict[str, Equipment]:
    return {
        "infantry_equipment": _infantry_equipment(),
        "artillery_equipment": _artillery_equipment(),
    }


def _sub_units() -> dict[str, SubUnit]:
    return {
        "infantry": _infantry_battalion(),
        "artillery": _artillery_battalion(),
        "engineer": _engineer_support(),
    }


def test_pure_infantry_template() -> None:
    # 7 infantry battalions, no support. Should sum cleanly.
    t = Template(name="7-inf", line=[TemplateLine(sub_unit="infantry", count=7)])
    stats = aggregate_stats(t, _sub_units(), _equipment_for())

    assert stats.line_battalions == 7
    assert stats.support_companies == 0
    assert stats.combat_width == 14  # 7 * 2
    assert stats.soft_attack == 42  # 7 * 6
    assert stats.hard_attack == 7  # 7 * 1
    assert stats.ap_attack == 28  # 7 * 4
    assert stats.defense == 154  # 7 * 22
    assert stats.breakthrough == 21  # 7 * 3
    assert stats.max_strength == 175  # 7 * 25
    assert stats.manpower == 7000  # 7 * 1000
    assert stats.max_organisation == 60  # all the same
    # build_cost_ic is per battalion: 0.5 IC * 100 equipment = 50 IC per inf
    assert stats.build_cost_ic == 350  # 7 * 50


def test_seven_two_template() -> None:
    # 7 infantry + 2 artillery, no support.
    t = Template(
        name="7-2",
        line=[
            TemplateLine(sub_unit="infantry", count=7),
            TemplateLine(sub_unit="artillery", count=2),
        ],
    )
    stats = aggregate_stats(t, _sub_units(), _equipment_for())

    # combat width = 7*2 + 2*3 = 20
    assert stats.combat_width == 20
    # soft attack: inf 7*6=42, art per-batt 25 + (50/100 inf carry)? No --
    # in this simple model artillery contributes its own equipment stats once
    # per battalion. art battalion contribution is soft 25 (artillery) + 6 (infantry)
    # because the battalion `need`s both. So per art battalion: 25 + 6 = 31.
    # 7 inf * 6 + 2 art * 31 = 42 + 62 = 104.
    assert stats.soft_attack == 104
    # max_organisation: strength-weighted average across line battalions.
    # inf: org 60, str 25, count 7 -> strength total 175, weighted org 10500.
    # art: org 10, str 20, count 2 -> strength total 40, weighted org 400.
    # Average = (10500 + 400) / (175 + 40) = 10900 / 215 = ~50.7.
    assert stats.max_organisation == pytest.approx(10900 / 215)
    # IC: 7 inf * (0.5 * 100) + 2 art * (0.5 * 50 + 6 * 36)
    # = 7 * 50 + 2 * (25 + 216) = 350 + 2 * 241 = 350 + 482 = 832
    assert stats.build_cost_ic == 832


def test_template_with_support_does_not_add_combat_width() -> None:
    t = Template(
        name="7-inf-eng",
        line=[TemplateLine(sub_unit="infantry", count=7)],
        support=["engineer"],
    )
    stats = aggregate_stats(t, _sub_units(), _equipment_for())

    assert stats.line_battalions == 7
    assert stats.support_companies == 1
    # Support adds 0 combat width.
    assert stats.combat_width == 14
    # But support adds attack/defense from its equipment.
    # engineer needs 30 inf eq -> contributes 6 sa, 1 ha, 22 def, 3 brk per company.
    assert stats.soft_attack == 42 + 6
    assert stats.defense == 154 + 22
    assert stats.breakthrough == 21 + 3
    # IC: 7 inf * 50 + 1 eng * 0.5 * 30 = 350 + 15 = 365
    assert stats.build_cost_ic == 365


def test_missing_sub_unit_silently_skipped() -> None:
    t = Template(
        name="bad",
        line=[
            TemplateLine(sub_unit="infantry", count=3),
            TemplateLine(sub_unit="ghost", count=99),
        ],
    )
    stats = aggregate_stats(t, _sub_units(), _equipment_for())
    assert stats.line_battalions == 3  # the ghost entry is dropped


def test_support_contribution_matches_aggregate_stats() -> None:
    """A cached support contribution plus the line-only stats must equal
    aggregate_stats on the full template. This is the invariant the
    per-cell optimizer relies on to avoid re-walking the line list for
    every (skeleton, support_subset) pair."""
    sub_units = _sub_units()
    equipment_for = _equipment_for()
    skeleton = Template(name="", line=[TemplateLine(sub_unit="infantry", count=7)])
    full = Template(
        name="",
        line=[TemplateLine(sub_unit="infantry", count=7)],
        support=["engineer"],
    )
    base = aggregate_stats(skeleton, sub_units, equipment_for)
    contrib = support_contribution("engineer", sub_units, equipment_for)
    assert contrib is not None
    expected = aggregate_stats(full, sub_units, equipment_for)

    # Apply the cached increments and verify each summed field matches.
    assert base.soft_attack + contrib["soft_attack"] == expected.soft_attack
    assert base.hard_attack + contrib["hard_attack"] == expected.hard_attack
    assert base.defense + contrib["defense"] == expected.defense
    assert base.breakthrough + contrib["breakthrough"] == expected.breakthrough
    assert base.build_cost_ic + contrib["build_cost_ic"] == expected.build_cost_ic
    assert base.manpower + int(contrib["manpower"]) == expected.manpower


def test_support_contribution_unknown_name_returns_none() -> None:
    sub_units = _sub_units()
    equipment_for = _equipment_for()
    assert support_contribution("not_a_real_support", sub_units, equipment_for) is None


def test_zero_count_is_ignored() -> None:
    t = Template(
        name="zero",
        line=[
            TemplateLine(sub_unit="infantry", count=0),
            TemplateLine(sub_unit="infantry", count=2),
        ],
    )
    stats = aggregate_stats(t, _sub_units(), _equipment_for())
    assert stats.line_battalions == 2
