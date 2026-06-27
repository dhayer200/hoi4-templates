---
id: HOI4-011
title: Website shell — browse land matrix
tier: 2
status: done
depends: HOI4-010
---

## Problem

PDF cookbook is not browsable on the web. We need a one-stop meta site starting with land templates filtered by region × era × wealth × role.

## User stories

**US-A:** As a player, I pick region, era, wealth, and role and see the optimizer's best template with stats.

**US-B:** As a visitor, I see that air and navy sections are planned without broken links.

## Acceptance criteria

- [x] `web/` Vite app loads `land_matrix.json` and renders the matching cell
- [x] Filters for all four matrix axes
- [x] Template shows line, three support layers, and key stats
- [x] `make web-dev` / `make web-build` work
- [x] `make pre-ship` (Python) still passes

## Tier rationale

T2 — read-only UI over committed JSON; no new domain logic.
