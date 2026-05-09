"""HOI4 game-file parser.

Parses Paradox plain-text files from a HOI4 install into typed dataclasses
and flat CSV tables. The generic parser lives in `paradox.py`; per-domain
extractors (units, equipment, terrain, tech) live in sibling modules.
"""

from .equipment import (
    Equipment,
    extract_equipments,
    parse_equipment_dir,
    parse_equipment_file,
)
from .paradox import Block, parse, parse_file
from .technologies import (
    Technology,
    extract_technologies,
    parse_technology_dir,
    parse_technology_file,
)
from .terrain import (
    Terrain,
    extract_terrain,
    parse_terrain_dir,
    parse_terrain_file,
)
from .units import SubUnit, extract_sub_units, parse_units_dir, parse_units_file

__all__ = [
    "Block",
    "Equipment",
    "SubUnit",
    "Technology",
    "Terrain",
    "extract_equipments",
    "extract_sub_units",
    "extract_technologies",
    "extract_terrain",
    "parse",
    "parse_equipment_dir",
    "parse_equipment_file",
    "parse_file",
    "parse_technology_dir",
    "parse_technology_file",
    "parse_terrain_dir",
    "parse_terrain_file",
    "parse_units_dir",
    "parse_units_file",
]
