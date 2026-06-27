"""Tests for air matrix optimizer with inline fixtures."""

from __future__ import annotations

from hoi4_templates.combat.equipment_set import equipment_for_era
from hoi4_templates.optimize.air_matrix import optimize_air_cell
from hoi4_templates.optimize.air_objectives import air_superiority_score
from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit


def _equipment_list() -> list[Equipment]:
    return [
        Equipment(
            name="fighter_equipment_1",
            archetype="small_plane_airframe",
            year=1936,
            is_buildable=True,
            air_attack=18,
            air_agility=50,
            build_cost_ic=24,
        ),
        Equipment(
            name="cas_equipment_2",
            archetype="small_plane_cas_airframe",
            year=1940,
            is_buildable=True,
            air_ground_attack=13,
            build_cost_ic=26,
        ),
    ]


def _sub_units() -> dict[str, SubUnit]:
    return {
        "fighter": SubUnit(
            name="fighter",
            land_air_wing_size=100,
            need={"small_plane_airframe": 1},
        ),
        "cas": SubUnit(
            name="cas",
            land_air_wing_size=100,
            need={"small_plane_cas_airframe": 1},
        ),
    }


def test_optimize_air_cell_picks_fighter_for_superiority() -> None:
    eq = equipment_for_era(_equipment_list(), "post_1940")
    result = optimize_air_cell(
        wing_pool=["fighter", "cas"],
        sub_units=_sub_units(),
        equipment_for=eq,
        objective=air_superiority_score,
        ic_cap=5000,
    )
    assert result is not None
    stats, score = result
    assert stats.wing_type == "fighter"
    assert score > 0
