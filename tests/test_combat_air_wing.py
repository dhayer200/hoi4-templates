"""Tests for air wing stat roll-up."""

from __future__ import annotations

from hoi4_templates.combat.air_wing import wing_stats
from hoi4_templates.parse.equipment import Equipment
from hoi4_templates.parse.units import SubUnit


def test_wing_stats_scales_by_plane_count() -> None:
    wing = SubUnit(
        name="fighter",
        land_air_wing_size=100,
        need={"small_plane_airframe": 1},
    )
    equipment_for = {
        "small_plane_airframe": Equipment(
            name="fighter_equipment_1",
            archetype="small_plane_airframe",
            year=1936,
            air_attack=18,
            air_agility=50,
            build_cost_ic=24,
        ),
    }
    stats = wing_stats(wing, equipment_for, plane_count=100)
    assert stats is not None
    assert stats.air_attack == 1800
    assert stats.build_cost_ic == 2400
