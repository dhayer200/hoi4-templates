"""Command-line entry point.

Subcommands:

  optimize-land  Run the land-template optimizer across the full
                 (region x era x wealth x role) matrix and write the
                 results as JSON to data/derived/.

Renderer subcommands are wired up once the cookbook and paper Typst
sources start consuming the matrix output.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from hoi4_templates.combat.equipment_set import equipment_for_era
from hoi4_templates.optimize.matrix import dump_matrix, run_matrix
from hoi4_templates.parse.equipment import parse_equipment_dir
from hoi4_templates.parse.terrain import parse_terrain_dir
from hoi4_templates.parse.units import parse_units_dir
from hoi4_templates.taxonomy import ERAS


def _resolve_install(value: str | None) -> Path | None:
    if value:
        return Path(value)
    env = os.environ.get("HOI4_INSTALL")
    if env:
        return Path(env)
    return None


def _cmd_optimize_land(args: argparse.Namespace) -> int:
    install = _resolve_install(args.install)
    if install is None:
        sys.stderr.write(
            "error: HOI4 install not specified. Pass --install or set HOI4_INSTALL.\n"
        )
        return 2
    if not install.exists():
        sys.stderr.write(f"error: HOI4 install path does not exist: {install}\n")
        return 2

    print(f"parsing HOI4 game data from {install}")
    sub_units = {s.name: s for s in parse_units_dir(install / "common" / "units")}
    equipments = parse_equipment_dir(install / "common" / "units" / "equipment")
    terrains = {
        t.name: t for t in parse_terrain_dir(install / "common" / "terrain")
    }
    print(
        f"  parsed {len(sub_units)} sub_units, {len(equipments)} equipment "
        f"variants, {len(terrains)} terrains"
    )

    equipment_by_era = {era: equipment_for_era(equipments, era) for era in ERAS}

    print(f"running matrix (progress={args.progress})")
    rows = run_matrix(
        sub_units=sub_units,
        equipment_by_era=equipment_by_era,
        terrains=terrains,
        progress=args.progress,
    )

    out_path = Path(args.out)
    dump_matrix(rows, out_path)

    filled = sum(1 for r in rows if r.winner is not None)
    print(f"wrote {out_path} ({len(rows)} rows, {filled} with a winner)")
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hoi4-templates")
    sub = parser.add_subparsers(dest="cmd", required=True)

    land = sub.add_parser(
        "optimize-land",
        help="Run the land-template matrix and write data/derived/land_matrix.json",
    )
    land.add_argument(
        "--install",
        help="Path to the HOI4 install (default: $HOI4_INSTALL)",
    )
    land.add_argument(
        "--out",
        default="data/derived/land_matrix.json",
        help="Output JSON path (default: data/derived/land_matrix.json)",
    )
    land.add_argument(
        "--progress",
        action="store_true",
        help="Print one line per cell as it is optimised",
    )
    land.set_defaults(func=_cmd_optimize_land)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
