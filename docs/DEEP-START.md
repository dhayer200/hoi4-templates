# Deep start — hoi4-templates

Day-one guide for this repo. **Workflow playbook:** [`/Users/mbp/brain/projects/deep-onboarding.md`](../../deep-onboarding.md) (Kapare 13-step SDLC).

## What this repo is

Python pipeline: parse HOI4 game files → optimize division templates → render paper + cookbook PDFs. Long-term: one-stop meta website (land, air, navy).

## First-time setup

```bash
cd hoi4-templates   # this repo
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
export HOI4_INSTALL="/path/to/Hearts of Iron IV"
make setup-hooks    # once — blocks direct push to main
make test           # baseline green (HOI4 integration tests skip without install)
```

## Daily commands

| Command | Purpose |
|---------|---------|
| `make test` | pytest |
| `make lint` | ruff + mypy |
| `make pre-ship` | lint + test + Typst PDFs (**required before done/PR**) |
| `make web-dev` | Vite dev server — browse land matrix |
| `make web-build` | Production build → `web/dist/` |
| `make data` | Re-run land matrix optimizer (needs `HOI4_INSTALL`) |
| `make all` | `data` + compile paper + cookbook |
| `make feature HOI4=012-short-name` | New feature branch |

## Ticket workflow

1. Create `docs/agentic/tickets/HOI4-NNN-short-title.md` (see `HOI4-000-example.md`)
2. Declare **tier** (T0–T4)
3. T3+: failing tests → implement → `make pre-ship`
4. T3+: Bugbot on branch before PR
5. Open PR **only when user asks**

## Key paths

```text
src/hoi4_templates/     parser, combat, optimizer
web/                    React meta browser (Phase 11)
data/derived/           committed matrix JSON
docs/agentic/tickets/   Kapare tickets
paper/  cookbook/       Typst → PDF
tests/                  pytest (mirrors src/)
```

## Tier examples (this project)

| Tier | Work |
|------|------|
| T0 | OVERVIEW, comments |
| T1 | Typst layout / styling |
| T2 | CLI subcommands, cookbook sections |
| T3 | Parser, combat model, optimizer, objectives |

Full tier table: `deep-onboarding.md`.
