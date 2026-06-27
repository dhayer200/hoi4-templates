---
id: HOI4-012
title: Air wing optimizer + matrix + web tab
tier: 3
status: done
depends: HOI4-011
---

## Problem

Land-only meta reference misses air wings. Need parse → optimize → JSON → web tab for air superiority, CAS, strat bombing, and naval strike roles.

## User stories

**US-A:** As a player, I filter region × era × wealth × air role and see the best wing type and plane count under IC cap.

**US-B:** As a maintainer, `make data-all` produces `air_matrix.json` with a winner in every cell.

## Acceptance criteria

- [x] Equipment parser includes air stats; wing stat roll-up in `combat/air_wing.py`
- [x] Air objectives and matrix optimizer (`optimize/air_*.py`)
- [x] `data/derived/air_matrix.json` — 450 rows, all winners
- [x] Web air tab wired to matrix
- [x] Tests: `test_combat_air_wing.py`, `test_optimize_air_matrix.py`
- [x] `make pre-ship` passes

## Tier rationale

T3 — new domain logic + optimizer + tests.

## Known limitations

- Single wing type per cell (no mixed wings)
- Tech bonuses not applied
- No plane designer variants
