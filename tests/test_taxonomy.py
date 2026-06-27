"""Tests for the taxonomy module."""

from __future__ import annotations

from hoi4_templates.parse.terrain import Terrain
from hoi4_templates.taxonomy import (
    ERAS,
    REGIONS,
    WEALTH_TIERS,
    regions_by_name,
    wealth_tier_for,
    weighted_combat_width,
)


def test_fifteen_regions_with_unique_names() -> None:
    assert len(REGIONS) == 15
    names = [r.name for r in REGIONS]
    assert len(set(names)) == len(names)


def test_terrain_weights_sum_to_about_one() -> None:
    for r in REGIONS:
        s = sum(r.terrain_weights.values())
        assert abs(s - 1.0) < 1e-6, f"{r.name} weights sum to {s}"


def test_two_eras() -> None:
    assert ERAS == ["pre_1940", "post_1940"]


def test_three_wealth_tiers_cover_factory_range() -> None:
    assert [t.name for t in WEALTH_TIERS] == ["poor", "middle", "rich"]
    for factories, expected in (
        (10, "poor"),
        (29, "poor"),
        (30, "middle"),
        (99, "middle"),
        (100, "rich"),
        (500, "rich"),
    ):
        tier = wealth_tier_for(factories)
        assert tier is not None
        assert tier.name == expected


def test_regions_by_name_lookup() -> None:
    by = regions_by_name()
    assert "balkans" in by
    assert by["balkans"].terrain_weights["mountain"] == 0.40


def test_weighted_combat_width_matches_expected() -> None:
    # Made-up terrains so we control the math.
    terrains = {
        "mountain": Terrain(name="mountain", combat_width=50),
        "plains": Terrain(name="plains", combat_width=70),
        "forest": Terrain(name="forest", combat_width=60),
    }
    region_by = regions_by_name()
    eastern = region_by["eastern_europe"]
    # eastern_europe weights: plains 0.55, marsh 0.15, forest 0.20, hills 0.10
    # marsh and hills missing from our terrain dict, so they're skipped.
    # Effective denominator = 0.55 + 0.20 = 0.75
    # Numerator = 70 * 0.55 + 60 * 0.20 = 38.5 + 12 = 50.5
    # 50.5 / 0.75 = 67.333...
    expected = (70 * 0.55 + 60 * 0.20) / (0.55 + 0.20)
    actual = weighted_combat_width(eastern, terrains)
    assert abs(actual - expected) < 1e-6


def test_weighted_combat_width_returns_zero_for_no_match() -> None:
    terrains = {"ocean": Terrain(name="ocean", is_water=True)}
    balkans = regions_by_name()["balkans"]
    assert weighted_combat_width(balkans, terrains) == 0.0
