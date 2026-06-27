# Development — hoi4-templates

**Canonical SDLC:** [`/Users/mbp/brain/projects/deep-onboarding.md`](../../deep-onboarding.md)

## Kapare 13-step (Tier 2+)

Every ticket `HOI4-NNN`:

```text
1 Slicer          → ticket + tier
2 StoryWeaver     → user stories + acceptance criteria
3 Challenger      → gaps, edge cases
4 Planner         → docs/agentic/work/HOI4-NNN/plan.md
5 Test Architect  → failing pytest FIRST (T3+)
6 Security        → threat model (T4 only; recommended T3)
7 Builder         → implement on feature branch
8 Test green      → make test
9 Verifier        → make pre-ship
10 Bugbot         → branch review (T3+)
11 Dockeeper      → ticket, OVERVIEW, README
12 Integrator     → full regression
13 Shipper        → PR when user asks
```

**6-step lite** for T0–T1 and simple T2: Slice → Plan → Build → Verify → Ship.

**Loopback:** step 8/9/10 fail → Builder. Challenger rejects → StoryWeaver.

## Branch workflow

```text
feature/HOI4-NNN-name → ticket → pre-ship → commit (when asked) → PR (when asked)
```

```bash
make feature HOI4=011-website-shell
make test
make pre-ship
```

Never push to `main` directly. `make setup-hooks` installs the guard.

## Pre-ship (definition of done)

Same checks agents must run before claiming complete:

```bash
make pre-ship
```

Runs: `ruff check` → `pytest` → `mypy` → Typst compile paper + cookbook.

Does **not** re-run `make data` (requires local HOI4 install). After optimizer changes, run `make data` separately and commit `land_matrix.json` when results should update.

## CI

GitHub Actions on push/PR: pytest, ruff, Typst PDF build (see `.github/workflows/ci.yml`).

## Testing pyramid

| Layer | Location | When |
|-------|----------|------|
| Unit | `tests/test_parse_*.py`, `test_combat_*.py`, `test_optimize_*.py` | Every T3 change |
| Integration | `tests/test_combat_real_data.py` | Local with `$HOI4_INSTALL` |
| Artifact | Typst compile in pre-ship / CI | Typst or matrix schema changes |

## Human gates

| Action | Rule |
|--------|------|
| Commit | User asked |
| Push | User asked |
| Open PR | User asked |
| Merge | User / repo owner |

Agents propose; they do not silently ship.

## Phase tracker

See root `OVERVIEW.md` for land / air / navy / website phases. Tie active work to a ticket in `docs/agentic/tickets/`.
