"""Tests for the line-template and support enumerators."""

from __future__ import annotations

from hoi4_templates.combat.template import Template, TemplateLine
from hoi4_templates.optimize.enumerate import (
    attach_supports,
    enumerate_line_templates,
)
from hoi4_templates.parse.units import SubUnit


def _sub_units() -> dict[str, SubUnit]:
    return {
        "infantry": SubUnit(
            name="infantry",
            combat_width=2,
            max_strength=25,
            max_organisation=60,
            manpower=1000,
            need={"infantry_equipment": 100},
        ),
        "artillery_brigade": SubUnit(
            name="artillery_brigade",
            combat_width=3,
            max_strength=20,
            max_organisation=10,
            manpower=500,
            need={"artillery_equipment": 36},
        ),
        "engineer": SubUnit(
            name="engineer",
            combat_width=0,
            max_strength=8,
            max_organisation=0,
            manpower=300,
            need={"infantry_equipment": 30},
        ),
    }


def _line_lookup(template: Template) -> dict[str, int]:
    return {entry.sub_unit: entry.count for entry in template.line}


def test_enumerate_width_20_with_inf_only() -> None:
    sus = _sub_units()
    templates = list(
        enumerate_line_templates(
            line_pool=["infantry"],
            sub_units=sus,
            width_target=20,
            width_tolerance=0,
        )
    )
    assert len(templates) == 1
    assert _line_lookup(templates[0]) == {"infantry": 10}


def test_enumerate_width_20_with_inf_and_art() -> None:
    sus = _sub_units()
    templates = list(
        enumerate_line_templates(
            line_pool=["infantry", "artillery_brigade"],
            sub_units=sus,
            width_target=20,
            width_tolerance=0,
        )
    )
    # Compositions with inf*2 + art*3 = 20:
    # 0 art -> 10 inf
    # 2 art -> inf*2 + 6 -> 14, so 7 inf and 2 art = 20
    # 4 art -> 12, so 4 inf and 4 art = 20
    # 6 art -> 18, so 1 inf and 6 art = 20
    line_dicts = {
        tuple(sorted(_line_lookup(t).items())) for t in templates
    }
    assert (("infantry", 10),) in line_dicts
    assert (("artillery_brigade", 2), ("infantry", 7)) in line_dicts
    assert (("artillery_brigade", 4), ("infantry", 4)) in line_dicts
    assert (("artillery_brigade", 6), ("infantry", 1)) in line_dicts


def test_enumerate_respects_width_tolerance() -> None:
    sus = _sub_units()
    templates = list(
        enumerate_line_templates(
            line_pool=["infantry", "artillery_brigade"],
            sub_units=sus,
            width_target=20,
            width_tolerance=1,
        )
    )
    actual_widths = set()
    for t in templates:
        w = 0.0
        for entry in t.line:
            w += sus[entry.sub_unit].combat_width * entry.count
        actual_widths.add(w)
    # With tol=1 we accept [19, 21]. inf*2 sums are even, art*3 sums are
    # multiples of 3, so 19 (inf*8 + art*1) and 21 (inf*0 + art*7) are
    # both reachable.
    assert actual_widths.issubset({19, 20, 21})
    assert any(w in (19, 21) for w in actual_widths)


def test_enumerate_respects_per_type_cap() -> None:
    sus = _sub_units()
    templates = list(
        enumerate_line_templates(
            line_pool=["infantry", "artillery_brigade"],
            sub_units=sus,
            width_target=20,
            width_tolerance=0,
            max_per_type={"artillery_brigade": 2},
        )
    )
    for t in templates:
        line = _line_lookup(t)
        assert line.get("artillery_brigade", 0) <= 2


def test_enumerate_respects_per_type_minimum() -> None:
    sus = _sub_units()
    templates = list(
        enumerate_line_templates(
            line_pool=["infantry", "artillery_brigade"],
            sub_units=sus,
            width_target=20,
            width_tolerance=0,
            min_per_type={"artillery_brigade": 4},
        )
    )
    assert templates, "expected at least one composition meeting the minimum"
    for t in templates:
        line = _line_lookup(t)
        assert line.get("artillery_brigade", 0) >= 4
    line_dicts = {tuple(sorted(_line_lookup(t).items())) for t in templates}
    assert (("infantry", 10),) not in line_dicts


def test_attach_supports_yields_subsets() -> None:
    skeleton = Template(name="", line=[TemplateLine(sub_unit="infantry", count=7)])
    variants = list(attach_supports(skeleton, ["engineer", "recon"]))
    # 2^2 = 4 subsets: empty, {engineer}, {recon}, {engineer, recon}
    support_sets = sorted(tuple(sorted(t.support)) for t in variants)
    assert support_sets == [(), ("engineer",), ("engineer", "recon"), ("recon",)]


def test_attach_supports_respects_max() -> None:
    skeleton = Template(name="", line=[TemplateLine(sub_unit="infantry", count=7)])
    variants = list(
        attach_supports(skeleton, ["a", "b", "c", "d", "e", "f"], max_supports=5)
    )
    # 2^6 = 64 subsets total, but only those with <= 5 elements: 64 - 1 = 63
    assert len(variants) == 63
    assert all(len(t.support) <= 5 for t in variants)
