"""Tests for the era-based equipment chooser."""

from __future__ import annotations

from hoi4_templates.combat.equipment_set import (
    best_equipment_per_archetype,
    equipment_for_era,
)
from hoi4_templates.parse.equipment import Equipment


def _ie(name: str, year: int, sa: float, is_arch: bool = False) -> Equipment:
    return Equipment(
        name=name,
        archetype="infantry_equipment" if not is_arch else "",
        is_archetype=is_arch,
        year=year,
        soft_attack=sa,
    )


def _ae(name: str, year: int, sa: float, is_arch: bool = False) -> Equipment:
    return Equipment(
        name=name,
        archetype="artillery_equipment" if not is_arch else "",
        is_archetype=is_arch,
        year=year,
        soft_attack=sa,
    )


def test_picks_highest_year_variant() -> None:
    catalog = [
        _ie("infantry_equipment_1", 1936, 6),
        _ie("infantry_equipment_2", 1939, 9),
        _ie("infantry_equipment_3", 1942, 12),
    ]
    chosen = best_equipment_per_archetype(catalog, year_cutoff=1939)
    assert chosen["infantry_equipment"].name == "infantry_equipment_2"
    assert chosen["infantry_equipment"].soft_attack == 9


def test_skips_archetype_prototypes() -> None:
    catalog = [
        _ie("infantry_equipment", 1936, 3, is_arch=True),
        _ie("infantry_equipment_1", 1936, 6),
    ]
    chosen = best_equipment_per_archetype(catalog, year_cutoff=1936)
    assert chosen["infantry_equipment"].name == "infantry_equipment_1"


def test_filters_by_year_cutoff() -> None:
    catalog = [
        _ie("infantry_equipment_1", 1936, 6),
        _ie("infantry_equipment_2", 1939, 9),
    ]
    pre38 = best_equipment_per_archetype(catalog, year_cutoff=1938)
    assert pre38["infantry_equipment"].name == "infantry_equipment_1"


def test_returns_one_per_archetype() -> None:
    catalog = [
        _ie("infantry_equipment_1", 1936, 6),
        _ie("infantry_equipment_2", 1939, 9),
        _ae("artillery_equipment_1", 1934, 25),
        _ae("artillery_equipment_2", 1939, 30),
    ]
    chosen = best_equipment_per_archetype(catalog, year_cutoff=1939)
    assert set(chosen.keys()) == {"infantry_equipment", "artillery_equipment"}
    assert chosen["artillery_equipment"].soft_attack == 30


def test_era_wrapper_pre_1940() -> None:
    catalog = [
        _ie("infantry_equipment_1", 1936, 6),
        _ie("infantry_equipment_2", 1939, 9),
        _ie("infantry_equipment_3", 1942, 12),
    ]
    chosen = equipment_for_era(catalog, "pre_1940")
    assert chosen["infantry_equipment"].name == "infantry_equipment_2"


def test_era_wrapper_post_1940() -> None:
    catalog = [
        _ie("infantry_equipment_1", 1936, 6),
        _ie("infantry_equipment_2", 1939, 9),
        _ie("infantry_equipment_3", 1942, 12),
    ]
    chosen = equipment_for_era(catalog, "post_1940")
    assert chosen["infantry_equipment"].name == "infantry_equipment_3"


def test_era_wrapper_unknown_era_raises() -> None:
    import pytest

    with pytest.raises(ValueError, match="unknown era"):
        equipment_for_era([], "interwar")
