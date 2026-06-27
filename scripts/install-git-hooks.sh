#!/usr/bin/env bash
# Block accidental direct pushes to main.
set -euo pipefail

HOOKS_DIR=$(git rev-parse --git-dir)/hooks
mkdir -p "$HOOKS_DIR"

cat > "$HOOKS_DIR/pre-push" <<'EOF'
#!/bin/sh
while read local_ref local_sha remote_ref remote_sha; do
  case "$remote_ref" in
    refs/heads/main)
      echo ""
      echo "Blocked: direct push to main."
      echo "Use: make feature HOI4=NNN-name  →  commit  →  PR (when asked)"
      exit 1
      ;;
  esac
done
exit 0
EOF

chmod +x "$HOOKS_DIR/pre-push"
echo "Installed pre-push hook (blocks direct pushes to main)."
