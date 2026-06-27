#!/usr/bin/env bash
# Start a feature branch. Usage: ./scripts/new-feature.sh HOI4-011-short-name
set -euo pipefail

NAME="${1:-}"
if [[ -z "$NAME" ]]; then
  echo "Usage: ./scripts/new-feature.sh HOI4-NNN-short-name"
  echo "Example: ./scripts/new-feature.sh HOI4-011-website-shell"
  exit 1
fi

SLUG=$(echo "$NAME" | tr ' ' '-' | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9-]//g')
BRANCH="feature/${SLUG}"

git fetch origin main 2>/dev/null || true
git checkout main
git pull origin main 2>/dev/null || true
git checkout -b "$BRANCH"

echo ""
echo "Branch: $BRANCH"
echo "Next: ticket → make test → make pre-ship → commit (when asked) → PR (when asked)"
