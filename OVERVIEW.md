# hoi4-templates — project overview

Patch **1.19 / Thunder at the Gates** (with NCNS 1.17 doctrine & width changes). MIT license.

**SDLC:** [`/Users/mbp/brain/projects/deep-onboarding.md`](/Users/mbp/brain/projects/deep-onboarding.md) (Kapare 13-step). Repo guides: [docs/DEEP-START.md](docs/DEEP-START.md), [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

**North star:** a one-stop web reference for HOI4 meta — land, air, and navy — all driven by the same parse → optimize → render pipeline.

## What it is

A Python pipeline that reads raw Hearts of Iron IV game files, runs a multi-objective optimizer over every (region, era, wealth, role) cell in the game's design space, and renders two documents from the results:

- **paper/** — formal paper presenting the optimization model and case studies
- **cookbook/** — practical reference listing the optimal division template for every cell

Both documents are Typst sources compiled to PDF by `make all`.

---

## Repository layout

```
src/hoi4_templates/   Python package (parser, combat model, optimizer)
  parse/              Game-file parsers (+ air.py, navy.py stubs)
  combat/             Data model, stat roll-up, TAOG support layers
  optimize/           Enumerator, per-cell solver, matrix runners (land, air, navy)
  taxonomy.py         Region / era / wealth-tier definitions
  cli.py              Entry point (argparse)

data/
  derived/            Committed output (land_matrix.json, air_matrix.json, navy_matrix.json)
  raw/                Gitignored game files

paper/main.typ        Typst source for the paper
cookbook/main.typ     Typst source for the cookbook

tests/                pytest suite (mirrors src/ structure)
pyproject.toml        Build + deps
Makefile              optimize → typst compile
```

---

## Environment

| Variable | Purpose |
|---|---|
| `HOI4_INSTALL` | Path to local HOI4 install (`common/` lives inside) |

---

## Data flow

```
HOI4 install files
        |
        v
  parse/             paradox.py -> units.py / equipment.py / terrain.py / technologies.py
        |
  [SubUnit, Equipment, Terrain dicts]
        |
        v
  combat/            equipment_set.py -> picks best equipment per archetype per era
  combat/            template.py      -> aggregate_stats(), support layers
  combat/            layers.py        -> frontline / regimental / backline classification
        |
        v
  optimize/          enumerate.py  -> line skeletons (width ± tolerance)
  optimize/          cell.py       -> optimize_cell() across 3 support layers
  optimize/          matrix.py     -> run_matrix() -> list[MatrixRow]
        |
        v
  data/derived/land_matrix.json
  data/derived/air_matrix.json
  data/derived/navy_matrix.json
        |
        v
  cookbook/main.typ + paper/main.typ   (read JSON, compile to PDF)
  web/                                 (Vite app — all three domains)
```

---

## TAOG 1.19 land changes (implemented)

| Change | Status |
|---|---|
| Three support layers (frontline / regimental / backline) | Done |
| Regimental support slot (field guns, fire support, rockets) | Done |
| Army HQ templates (`army_hq` role) | Done |
| Support company stat modifiers (e.g. artillery −40% soft attack) | Done |
| Removed hard 5-support cap; shielding penalty in objectives | Done |
| Battalion-level stat modifiers (e.g. medium_armor +15% breakthrough) | Done |

Not yet: indirect-fire range/precision, hit profile, tech bonuses, terrain modifiers.

---

## Matrix dimensions

| Axis | Values | Count |
|---|---|---|
| Region | 15 terrain-weighted theaters | 15 |
| Era | pre_1940, post_1940 | 2 |
| Wealth tier | poor, middle, rich | 3 |
| Role | offensive, defensive, support, cost_efficient, space_marine, army_hq | 4–6 |

**390** land cells · **450** air cells · **450** navy cells (all with winners).

---

## CLI

```sh
export HOI4_INSTALL="/path/to/Hearts of Iron IV"
make setup-hooks
make pre-ship        # Kapare Verifier step
make all             # optimize + compile PDFs

python -m hoi4_templates.cli optimize-all --progress
python -m hoi4_templates.cli optimize-land --progress
```

Tickets: `docs/agentic/tickets/HOI4-NNN-*.md` · [deep-onboarding.md](/Users/mbp/brain/projects/deep-onboarding.md)

---

## Phase tracker

| # | Phase | Status |
|---|---|---|
| 1–6 | Scaffold through land matrix | done |
| 7 | Cookbook renderer — land | **done** |
| 8–10 | Paper draft | **done** (data-driven v1) |
| 11 | Website shell | **done** (`web/`) |
| 12 | Air wing optimizer + matrix + web tab | **done** |
| 13 | Naval TF optimizer + matrix + web tab | **done** |
| 14 | GitHub Pages deploy + CI web-build | **done** |
| 15–16 | Cookbook sections 2–4 (air, navy, designers) | pending |
| 17 | Final polish + unified web | pending |
