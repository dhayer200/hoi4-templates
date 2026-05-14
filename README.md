# hoi4-templates

Optimal land-division templates for Hearts of Iron IV, derived from the underlying combat math instead of community opinion. Built against patch 1.18 (April 2026) with the Götterdämmerung expansion.

Two outputs come out of the same Python pipeline:

1. A paper (`paper/paper.pdf`) presenting a multi-objective optimization model and ten case studies.
2. A cookbook (`cookbook/cookbook.pdf`) listing the optimal template for every combination of region, era, country wealth, and division role.

Both are built by parsing the game files, running a combat model, solving the per-cell optimization, and then rendering the documents with Typst.

## Requirements

- Python 3.12 or newer
- Typst (any recent version)
- A local Hearts of Iron IV install, with its path in the `HOI4_INSTALL` environment variable

## Setup

```sh
git clone <repo>
cd hoi4-templates
pip install -e '.[dev]'
export HOI4_INSTALL="/path/to/Hearts of Iron IV"
make all
```

`make all` parses the game files, runs the optimizer across the full matrix, and rebuilds both PDFs. To run only the optimizer:

```sh
python -m hoi4_templates.cli optimize-land --progress
```

The optimizer writes `data/derived/land_matrix.json`, one row per (region, era, wealth, role) cell.

## Layout

```
src/hoi4_templates/   parser, combat model, optimizer
data/                 raw (gitignored) and derived (committed) tables
paper/                Typst source for the paper
cookbook/             Typst source for the cookbook
tests/                pytest suite
```

## Status

Early scaffold. See `/Users/mbp/.claude/plans/i-would-like-to-bright-quail.md` (locally, not in this repo) for the full project plan.

## License

MIT. See `LICENSE`.
