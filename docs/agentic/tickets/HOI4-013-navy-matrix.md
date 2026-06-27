---
id: HOI4-013
title: Naval task-force optimizer + matrix + web tab
tier: 3
status: done
depends: HOI4-012
---

## Problem

Navy meta needs the same pipeline as land and air: homogeneous ship stacks optimized per role under scaled IC budgets.

## User stories

**US-A:** As a player, I pick region × era × wealth × navy role and see the best ship type and count.

**US-B:** As a maintainer, navy IC caps scale 3× (poor) / 6× (middle) / ∞ (rich) above land caps.

## Acceptance criteria

- [x] Equipment parser includes naval stats; ship roll-up in `combat/ship.py`
- [x] Navy objectives and matrix optimizer (`optimize/navy_*.py`)
- [x] `data/derived/navy_matrix.json` — 450 rows, all winners
- [x] Web navy tab wired to matrix
- [x] `make pre-ship` passes

## Tier rationale

T3 — new domain logic + optimizer.

## Known limitations

- Homogeneous stacks only (no mixed task forces)
- No ship designer / module variants
- Tech bonuses not applied
