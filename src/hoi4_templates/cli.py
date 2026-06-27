"""Command-line entry point."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from hoi4_templates.combat.equipment_set import equipment_for_era
from hoi4_templates.optimize.air_matrix import dump_air_matrix, run_air_matrix
from hoi4_templates.optimize.matrix import dump_matrix, run_matrix
from hoi4_templates.optimize.navy_matrix import dump_navy_matrix, run_navy_matrix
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


def _load_game_data(install: Path) -> tuple[dict, list, dict]:
    sub_units = {s.name: s for s in parse_units_dir(install / "common" / "units")}
    equipments = parse_equipment_dir(install / "common" / "units" / "equipment")
    terrains = {
        t.name: t for t in parse_terrain_dir(install / "common" / "terrain")
    }
    return sub_units, equipments, terrains


def _cmd_optimize_land(args: argparse.Namespace) -> int:
    install = _resolve_install(args.install)
    if install is None or not install.exists():
        sys.stderr.write("error: valid HOI4 install required (--install or HOI4_INSTALL).\n")
        return 2

    print(f"parsing HOI4 game data from {install}")
    sub_units, equipments, terrains = _load_game_data(install)
    print(
        f"  parsed {len(sub_units)} sub_units, {len(equipments)} equipment "
        f"variants, {len(terrains)} terrains"
    )

    equipment_by_era = {era: equipment_for_era(equipments, era) for era in ERAS}

    print(f"running land matrix (progress={args.progress})")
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


def _cmd_optimize_air(args: argparse.Namespace) -> int:
    install = _resolve_install(args.install)
    if install is None or not install.exists():
        sys.stderr.write("error: valid HOI4 install required (--install or HOI4_INSTALL).\n")
        return 2

    print(f"parsing HOI4 game data from {install}")
    sub_units, equipments, _ = _load_game_data(install)
    equipment_by_era = {era: equipment_for_era(equipments, era) for era in ERAS}

    print(f"running air matrix (progress={args.progress})")
    rows = run_air_matrix(
        sub_units=sub_units,
        equipment_by_era=equipment_by_era,
        progress=args.progress,
    )

    out_path = Path(args.out)
    dump_air_matrix(rows, out_path)
    filled = sum(1 for r in rows if r.winner is not None)
    print(f"wrote {out_path} ({len(rows)} rows, {filled} with a winner)")
    return 0


def _cmd_optimize_navy(args: argparse.Namespace) -> int:
    install = _resolve_install(args.install)
    if install is None or not install.exists():
        sys.stderr.write("error: valid HOI4 install required (--install or HOI4_INSTALL).\n")
        return 2

    print(f"parsing HOI4 game data from {install}")
    sub_units, equipments, _ = _load_game_data(install)
    equipment_by_era = {era: equipment_for_era(equipments, era) for era in ERAS}

    print(f"running navy matrix (progress={args.progress})")
    rows = run_navy_matrix(
        sub_units=sub_units,
        equipment_by_era=equipment_by_era,
        progress=args.progress,
    )

    out_path = Path(args.out)
    dump_navy_matrix(rows, out_path)
    filled = sum(1 for r in rows if r.winner is not None)
    print(f"wrote {out_path} ({len(rows)} rows, {filled} with a winner)")
    return 0


def _cmd_optimize_all(args: argparse.Namespace) -> int:
    outputs = {
        "land": "data/derived/land_matrix.json",
        "air": "data/derived/air_matrix.json",
        "navy": "data/derived/navy_matrix.json",
    }
    for name, handler in (
        ("land", _cmd_optimize_land),
        ("air", _cmd_optimize_air),
        ("navy", _cmd_optimize_navy),
    ):
        print(f"\n=== {name} ===")
        args.out = outputs[name]
        rc = handler(args)
        if rc != 0:
            return rc
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hoi4-templates")
    sub = parser.add_subparsers(dest="cmd", required=True)

    def add_common(p: argparse.ArgumentParser, default_out: str) -> None:
        p.add_argument("--install", help="Path to HOI4 install (default: $HOI4_INSTALL)")
        p.add_argument("--out", default=default_out, help="Output JSON path")
        p.add_argument("--progress", action="store_true", help="Print one line per cell")

    land = sub.add_parser("optimize-land", help="Run land division matrix")
    add_common(land, "data/derived/land_matrix.json")
    land.set_defaults(func=_cmd_optimize_land)

    air = sub.add_parser("optimize-air", help="Run air wing matrix")
    add_common(air, "data/derived/air_matrix.json")
    air.set_defaults(func=_cmd_optimize_air)

    navy = sub.add_parser("optimize-navy", help="Run naval task-force matrix")
    add_common(navy, "data/derived/navy_matrix.json")
    navy.set_defaults(func=_cmd_optimize_navy)

    all_cmd = sub.add_parser("optimize-all", help="Run land + air + navy matrices")
    add_common(all_cmd, "data/derived/land_matrix.json")
    all_cmd.set_defaults(func=_cmd_optimize_all)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
