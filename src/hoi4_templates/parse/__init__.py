"""HOI4 game-file parser.

Parses Paradox plain-text files from a HOI4 install into typed dataclasses
and flat CSV tables. The generic parser lives in `paradox.py`; per-domain
extractors (units, equipment, terrain, tech) live in sibling modules.
"""

from .paradox import Block, parse, parse_file
from .units import SubUnit, extract_sub_units, parse_units_dir, parse_units_file

__all__ = [
    "Block",
    "SubUnit",
    "extract_sub_units",
    "parse",
    "parse_file",
    "parse_units_dir",
    "parse_units_file",
]
