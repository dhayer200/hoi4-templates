"""Region, era, and wealth-tier taxonomy.

A "cell" of the optimization matrix is the tuple
(region, era, wealth_tier, role). This module defines those axes:

- 15 regions, each with a weighted mix of HOI4 terrain types and a
  list of canonical country tags that fall into that region.
- 2 eras (pre-1940, post-1940) keyed to equipment-chooser cutoffs.
- 3 wealth tiers gated on 1936 industrial capacity.

Country tags are HOI4 internal codes (e.g. "YUG" for Yugoslavia, "JAP"
for Japan). The canonical lists are starting points and are edited
freely once the optimizer runs and we sanity-check the wealth bucketing
against the actual factory counts in common/countries/*.txt.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from hoi4_templates.parse.terrain import Terrain


@dataclass
class Region:
    """A geographic region described by its terrain mix and member nations.

    `terrain_weights` keys must match terrain names in
    `common/terrain/00_terrain.txt`. Weights should sum to ~1.0.
    """

    name: str
    terrain_weights: dict[str, float]
    canonical_countries: list[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class WealthTier:
    """An income bucket gated on 1936 industrial capacity.

    `min_factories` is inclusive, `max_factories` is inclusive. Tiers
    are non-overlapping and cover [0, +infinity) together.
    """

    name: str
    min_factories: int
    max_factories: int
    canonical_countries: list[str] = field(default_factory=list)


# 15 regions covering most non-trivial HOI4 starts. Terrain weights are
# rough estimates; the user can refine them once we sample real-world
# tile distributions per region. Country tags are starting points.
REGIONS: list[Region] = [
    Region(
        name="balkans",
        terrain_weights={
            "mountain": 0.40,
            "hills": 0.30,
            "forest": 0.20,
            "plains": 0.10,
        },
        canonical_countries=["YUG", "ROM", "BUL", "GRE", "ALB", "HUN", "TUR"],
        notes="Mountainous terrain dominates; favours mountaineers + arty.",
    ),
    Region(
        name="western_europe",
        terrain_weights={
            "plains": 0.50,
            "urban": 0.20,
            "forest": 0.20,
            "hills": 0.10,
        },
        canonical_countries=["FRA", "BEL", "HOL", "LUX", "ENG", "IRE"],
        notes="Open plains plus dense urban; mech and tank shine.",
    ),
    Region(
        name="eastern_europe",
        terrain_weights={
            "plains": 0.55,
            "marsh": 0.15,
            "forest": 0.20,
            "hills": 0.10,
        },
        canonical_countries=["POL", "SOV", "CZE", "LIT", "LAT", "EST"],
        notes="Vast plains; mobile warfare; marsh in Pripyat slows armor.",
    ),
    Region(
        name="iberia_italy",
        terrain_weights={
            "hills": 0.35,
            "mountain": 0.25,
            "plains": 0.20,
            "urban": 0.20,
        },
        canonical_countries=["SPR", "POR", "ITA"],
        notes="Mountain spines; urban Italy; Iberian hills.",
    ),
    Region(
        name="scandinavia",
        terrain_weights={
            "forest": 0.40,
            "mountain": 0.25,
            "marsh": 0.15,
            "plains": 0.20,
        },
        canonical_countries=["SWE", "NOR", "FIN", "DEN"],
        notes="Forested, snowed-in much of the year; Finland is mountain.",
    ),
    Region(
        name="north_africa",
        terrain_weights={
            "desert": 0.70,
            "plains": 0.20,
            "hills": 0.10,
        },
        canonical_countries=["EGY", "LIB", "MOR", "TUN", "ALG"],
        notes="Desert with coastal plains; reliability and fuel matter.",
    ),
    Region(
        name="sub_saharan_africa",
        terrain_weights={
            "jungle": 0.40,
            "plains": 0.30,
            "hills": 0.20,
            "desert": 0.10,
        },
        canonical_countries=["SAF", "ETH", "LIB"],
        notes="Jungle corridors plus open savanna.",
    ),
    Region(
        name="middle_east",
        terrain_weights={
            "desert": 0.50,
            "hills": 0.25,
            "urban": 0.15,
            "mountain": 0.10,
        },
        canonical_countries=["TUR", "PER", "IRQ", "SAU"],
        notes="Desert with mountain frontiers; oil-rich.",
    ),
    Region(
        name="central_asia",
        terrain_weights={
            "plains": 0.45,
            "desert": 0.25,
            "mountain": 0.20,
            "hills": 0.10,
        },
        canonical_countries=["AFG", "TAN"],
        notes="Steppe and mountain; logistics dominate.",
    ),
    Region(
        name="east_asia",
        terrain_weights={
            "mountain": 0.30,
            "forest": 0.25,
            "urban": 0.20,
            "plains": 0.25,
        },
        canonical_countries=["JAP", "CHI", "MAN", "MEN", "KOR"],
        notes="Heterogeneous; China inland is mountain, coast is urban.",
    ),
    Region(
        name="southeast_asia",
        terrain_weights={
            "jungle": 0.55,
            "marsh": 0.20,
            "hills": 0.15,
            "plains": 0.10,
        },
        canonical_countries=["SIA"],
        notes="Jungle dominates; amphibious and marines for islands.",
    ),
    Region(
        name="south_asia",
        terrain_weights={
            "jungle": 0.40,
            "plains": 0.30,
            "mountain": 0.20,
            "hills": 0.10,
        },
        canonical_countries=["RAJ", "NEP", "BHU"],
        notes="Indian subcontinent; varied terrain.",
    ),
    Region(
        name="north_america",
        terrain_weights={
            "plains": 0.50,
            "forest": 0.25,
            "urban": 0.15,
            "hills": 0.10,
        },
        canonical_countries=["USA", "CAN", "MEX"],
        notes="Continental plains with northern forest and urban industrial belts.",
    ),
    Region(
        name="latin_america",
        terrain_weights={
            "jungle": 0.40,
            "mountain": 0.25,
            "plains": 0.25,
            "hills": 0.10,
        },
        canonical_countries=["BRA", "ARG", "COL", "VEN", "CHL", "BOL", "PRU"],
        notes="Andes spine plus Amazon basin plus pampas.",
    ),
    Region(
        name="pacific_islands",
        terrain_weights={
            "jungle": 0.50,
            "marsh": 0.20,
            "hills": 0.15,
            "plains": 0.15,
        },
        canonical_countries=["AST", "NZL", "PHI"],
        notes="Amphibious-heavy; marines and naval-aviation lean.",
    ),
]


# Era cutoffs match those in combat.equipment_set.
ERAS: list[str] = ["pre_1940", "post_1940"]


WEALTH_TIERS: list[WealthTier] = [
    WealthTier(
        name="poor",
        min_factories=0,
        max_factories=29,
        canonical_countries=["YUG", "ROM", "EGY", "BRA", "ARG", "PER"],
    ),
    WealthTier(
        name="middle",
        min_factories=30,
        max_factories=99,
        canonical_countries=["ITA", "JAP", "POL", "TUR", "SPR", "CHI"],
    ),
    WealthTier(
        name="rich",
        min_factories=100,
        max_factories=10_000,
        canonical_countries=["USA", "GER", "SOV", "ENG", "FRA"],
    ),
]


def regions_by_name() -> dict[str, Region]:
    return {r.name: r for r in REGIONS}


def wealth_tier_for(factories: int) -> WealthTier | None:
    """Return the wealth tier whose factory range contains `factories`."""
    for tier in WEALTH_TIERS:
        if tier.min_factories <= factories <= tier.max_factories:
            return tier
    return None


def weighted_combat_width(
    region: Region, terrains: Mapping[str, Terrain]
) -> float:
    """Return the weighted-average per-tile combat width for a region.

    HOI4 has flexible combat width up to 80 in 1.18; the baseline width
    we use as the optimizer target should match the typical battlefield
    in that region. We weight per-terrain `combat_width` (the per-direction
    width that terrain allows) by the region's terrain mix.

    Terrains absent from `terrains` or with combat_width = 0 are skipped.
    If no terrain in the region maps to a width, returns 0.0.
    """
    total_w = 0.0
    total_width = 0.0
    for terrain_name, weight in region.terrain_weights.items():
        terrain = terrains.get(terrain_name)
        if terrain is None or terrain.combat_width <= 0:
            continue
        total_width += terrain.combat_width * weight
        total_w += weight
    return total_width / total_w if total_w > 0 else 0.0
