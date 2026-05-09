"""Extract technology definitions from common/technologies/*.txt.

We capture the identifying fields a downstream consumer needs to gate units
and equipment by era: start_year, the equipment / sub_unit / module unlock
lists, and the tech's folder and categories. Stat-bonus blocks nested inside
each tech (e.g. `infantry_equipment = { soft_attack = 0.10 }`) are not
extracted here yet; they belong with the combat-model code.

Tech files mix variable definitions like `@1918 = 0` with the actual
`technologies = { ... }` block; we keep only the latter.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .paradox import Block, Value, parse_file


@dataclass
class Technology:
    name: str
    start_year: int = 0
    research_cost: float = 0.0
    folder: str = ""
    categories: list[str] = field(default_factory=list)
    enable_subunits: list[str] = field(default_factory=list)
    enable_equipments: list[str] = field(default_factory=list)
    enable_equipment_modules: list[str] = field(default_factory=list)
    leads_to: list[str] = field(default_factory=list)
    source_file: str = ""


def _names_inside(val: Value | None) -> list[str]:
    """Collect bare identifier-style names from either a list or a mixed-content
    Block (where bare entries live under empty-string keys)."""
    out: list[str] = []
    if isinstance(val, list):
        out.extend(str(item) for item in val if isinstance(item, str))
    elif isinstance(val, Block):
        for k, v in val.items:
            if k == "" and isinstance(v, str):
                out.append(v)
    return out


def _extract_tech(name: str, block: Block, source_file: str) -> Technology:
    t = Technology(name=name, source_file=source_file)
    for key, val in block.items:
        match key:
            case "start_year":
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    t.start_year = int(val)
            case "research_cost":
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    t.research_cost = float(val)
            case "folder":
                if isinstance(val, Block):
                    folder_name = val.get("name")
                    if isinstance(folder_name, str):
                        t.folder = folder_name
            case "categories":
                t.categories = _names_inside(val)
            case "enable_subunits":
                t.enable_subunits = _names_inside(val)
            case "enable_equipments":
                t.enable_equipments = _names_inside(val)
            case "enable_equipment_modules":
                t.enable_equipment_modules = _names_inside(val)
            case "path":
                if isinstance(val, Block):
                    target = val.get("leads_to_tech")
                    if isinstance(target, str):
                        t.leads_to.append(target)
            case _:
                pass
    return t


def extract_technologies(block: Block, source_file: str = "") -> list[Technology]:
    """Pull every Technology entry out of a `technologies = { ... }` block.

    Skips variable definitions (entries with non-Block values like `@1918 = 0`).
    """
    tech_block = block.get("technologies")
    if not isinstance(tech_block, Block):
        return []
    out: list[Technology] = []
    for name, val in tech_block.items:
        if not isinstance(val, Block):
            continue  # skip @1918 = 0 style variable definitions
        if name.startswith("@"):
            continue
        out.append(_extract_tech(name, val, source_file))
    return out


def parse_technology_file(path: Path) -> list[Technology]:
    return extract_technologies(parse_file(path), source_file=path.name)


def parse_technology_dir(tech_dir: Path) -> list[Technology]:
    out: list[Technology] = []
    for txt in sorted(tech_dir.glob("*.txt")):
        out.extend(parse_technology_file(txt))
    return out
