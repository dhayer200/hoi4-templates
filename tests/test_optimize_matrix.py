"""Tests for the matrix runner."""

from __future__ import annotations

import json
from pathlib import Path

from hoi4_templates.optimize.matrix import (
    MAX_WIDTH_TARGET,
    MIN_WIDTH_TARGET,
    WEALTH_IC_CAP,
    dump_matrix,
    run_matrix,
)
from hoi4_templates.optimize.roles import roles_for_cell
from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.terrain import Terrain
from hoi4_templates.parse.units import SubUnit
from hoi4_templates.taxonomy import Region


def _tiny_sub_units() -> dict[str, SubUnit]:
    return {
        "infantry": SubUnit(
            name="infantry",
            combat_width=2,
            max_strength=25,
            max_organisation=60,
            manpower=1000,
            need={"infantry_equipment": 100},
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


def _tiny_equipment() -> dict[str, Equipment]:
    return {
        "infantry_equipment": Equipment(
            name="ie",
            archetype="infantry_equipment",
            year=1939,
            soft_attack=9,
            defense=28,
            breakthrough=4,
            build_cost_ic=0.5,
        ),
    }


def _toy_region() -> Region:
    return Region(
        name="toy",
        terrain_weights={"plains": 1.0},
        canonical_countries=["TOY"],
    )


def _toy_terrains() -> dict[str, Terrain]:
    return {"plains": Terrain(name="plains", combat_width=70)}


def test_run_matrix_emits_one_row_per_applicable_role() -> None:
    sub_units = _tiny_sub_units()
    eq = _tiny_equipment()
    rows = run_matrix(
        sub_units=sub_units,
        equipment_by_era={"pre_1940": eq, "post_1940": eq},
        terrains=_toy_terrains(),
        regions=[_toy_region()],
    )
    # 1 region * 2 eras * 3 wealth = 6 cells. Each cell gets every role that
    # `roles_for_cell` says applies. Verify count matches the catalog.
    expected_rows = sum(
        len(roles_for_cell(era, wealth))
        for era in ("pre_1940", "post_1940")
        for wealth in ("poor", "middle", "rich")
    )
    assert len(rows) == expected_rows


def test_run_matrix_clamps_width_target() -> None:
    sub_units = _tiny_sub_units()
    eq = _tiny_equipment()
    # A region with a tiny terrain width should clamp up to MIN_WIDTH_TARGET.
    tiny_region = Region(
        name="tiny",
        terrain_weights={"smol": 1.0},
        canonical_countries=[],
    )
    terrains = {"smol": Terrain(name="smol", combat_width=10)}
    rows = run_matrix(
        sub_units=sub_units,
        equipment_by_era={"pre_1940": eq, "post_1940": eq},
        terrains=terrains,
        regions=[tiny_region],
    )
    for row in rows:
        assert MIN_WIDTH_TARGET <= row.width_target <= MAX_WIDTH_TARGET


def test_dump_matrix_writes_json_with_inf_as_null(tmp_path: Path) -> None:
    sub_units = _tiny_sub_units()
    eq = _tiny_equipment()
    rows = run_matrix(
        sub_units=sub_units,
        equipment_by_era={"pre_1940": eq, "post_1940": eq},
        terrains=_toy_terrains(),
        regions=[_toy_region()],
    )
    out = tmp_path / "matrix.json"
    dump_matrix(rows, out)
    payload = json.loads(out.read_text())
    assert isinstance(payload, list)
    # Rich wealth has unbounded IC; that should serialise as null, not Infinity.
    rich_rows = [r for r in payload if r["wealth"] == "rich"]
    assert rich_rows
    assert all(r["ic_cap"] is None for r in rich_rows)
    # And poor wealth should keep its numeric cap.
    poor_rows = [r for r in payload if r["wealth"] == "poor"]
    assert all(r["ic_cap"] == WEALTH_IC_CAP["poor"] for r in poor_rows)
