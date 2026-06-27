# hoi4-templates

Optimal HOI4 meta reference — **land, air, and navy** — derived from game-file math instead of forum opinion. Built against **patch 1.19 (Thunder at the Gates)** with NCNS doctrine changes.

**SDLC:** All work follows the [Kapare 13-step pipeline](/Users/mbp/brain/projects/deep-onboarding.md). Start here: [docs/DEEP-START.md](docs/DEEP-START.md) · [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)

Two outputs come from the same Python pipeline:

1. A paper (`paper/paper.pdf`) presenting the optimization model and results snapshot.
2. A cookbook (`cookbook/cookbook.pdf`) listing the optimal template for every (region, era, wealth, role) cell.

Long-term goal: a **website** that unifies land, air, and navy matrices as a one-stop meta guide (`web/` — deploys to GitHub Pages on push to `main`).

## Requirements

- Python 3.12+
- Typst
- Local Hearts of Iron IV install (`HOI4_INSTALL`)

## Setup

```sh
pip install -e '.[dev]'
export HOI4_INSTALL="/path/to/Hearts of Iron IV"
make setup-hooks   # once — blocks direct push to main
make pre-ship        # lint + test + mypy + PDFs (required before PR)
make web-dev         # localhost meta browser
make web-build       # static site → web/dist/
make all             # optimize land + air + navy + PDFs + web build (needs HOI4 install)
```

`make all` runs all three optimizers and rebuilds PDFs plus the static site.

```sh
python -m hoi4_templates.cli optimize-all --progress
```

Output: `data/derived/land_matrix.json`, `air_matrix.json`, `navy_matrix.json`

## What's in 1.19

- Three support layers (frontline / regimental / backline)
- Regimental support: field guns, fire support, rocket batteries
- Army HQ templates (TAOG)
- No hard 5-support cap (optimizer models artillery shielding)
- Support battalion stat modifiers applied to roll-ups

## Layout

```
src/hoi4_templates/   parser, combat model, optimizer
web/                  Vite + React meta browser (land + air + navy)
data/derived/         committed matrix JSON (land, air, navy)
paper/ + cookbook/    Typst → PDF
docs/agentic/         Kapare tickets (HOI4-NNN)
tests/
.cursor/rules/        SDLC rules → deep-onboarding.md
```

## Status

Phases 1–14 complete: land + air + navy matrices, web browser, GitHub Pages deploy workflow. Cookbook air/navy sections and plane/ship designer modeling are next.

## Deploy (GitHub Pages)

1. Repo **Settings → Pages → Build and deployment → Source: GitHub Actions**
2. Push to `main` — `.github/workflows/pages.yml` builds `web/dist` and publishes
3. Site URL: `https://<user>.github.io/<repo>/`

## License

MIT. See `LICENSE`.
