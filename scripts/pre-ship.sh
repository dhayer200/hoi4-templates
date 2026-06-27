#!/usr/bin/env bash
# Pre-ship: same checks agents must pass before claiming done or opening a PR.
# See /Users/mbp/brain/projects/deep-onboarding.md (Verifier step).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-.venv/bin/python}"

if [[ ! -x "$PYTHON" ]]; then
  echo "error: $PYTHON not found — run: python3 -m venv .venv && pip install -e '.[dev]'"
  exit 1
fi

echo "→ ruff"
"$PYTHON" -m ruff check src tests

echo "→ pytest"
"$PYTHON" -m pytest

echo "→ mypy"
"$PYTHON" -m mypy

echo "→ typst (paper + cookbook)"
if ! command -v typst >/dev/null 2>&1; then
  echo "error: typst not installed — required for pre-ship"
  exit 1
fi
if [[ ! -f data/derived/land_matrix.json ]]; then
  echo "error: data/derived/land_matrix.json missing — run make data-all or restore from git"
  exit 1
fi
if [[ ! -f data/derived/air_matrix.json ]]; then
  echo "error: data/derived/air_matrix.json missing — run make data-all or restore from git"
  exit 1
fi
if [[ ! -f data/derived/navy_matrix.json ]]; then
  echo "error: data/derived/navy_matrix.json missing — run make data-all or restore from git"
  exit 1
fi
typst compile --root . paper/main.typ paper/paper.pdf
typst compile --root . cookbook/main.typ cookbook/cookbook.pdf

echo "→ web build"
(cd web && npm ci && npm run build)

echo ""
echo "pre-ship passed — safe to commit (when asked) and open a PR (when asked)"
