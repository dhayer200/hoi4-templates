---
id: HOI4-014
title: GitHub Pages deploy + CI web-build
tier: 2
status: done
depends: HOI4-013
---

## Problem

The meta browser only runs locally. CI should verify the static site builds; main branch should deploy to GitHub Pages.

## User stories

**US-A:** As a visitor, I open the published site and browse land, air, and navy tabs.

**US-B:** As a maintainer, every PR runs `web-build`; pushes to main deploy automatically.

## Acceptance criteria

- [x] `.github/workflows/ci.yml` — separate `web-build` job
- [x] `.github/workflows/pages.yml` — build with `VITE_BASE=/<repo>/`, deploy via GitHub Pages
- [x] `scripts/pre-ship.sh` checks all three matrices and runs web build
- [x] `web/vite.config.ts` uses `VITE_BASE` env var

## Deploy notes

1. Enable GitHub Pages: Settings → Pages → Source = **GitHub Actions**
2. After first push to `main`, site URL is `https://<user>.github.io/<repo>/`

## Tier rationale

T2 — CI/deploy wiring, no new domain logic.
