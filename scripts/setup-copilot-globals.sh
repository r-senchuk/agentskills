#!/bin/sh
# Compatibility notice only. Never installs, replaces or deletes anything.
cat <<'EOF'
The broad all-client bootstrap is retired. No changes were made.
Use the selective Python maintenance entrypoint instead:
  python3 scripts/skill_library.py install SKILL_NAME
Preview is the default; add --apply only after reviewing selected links.
  python3 scripts/skill_library.py migration-preview
See docs/maintenance.md. Legacy --force and platform flags are not supported.
EOF
case "${1:-}" in --help|-h|--dry-run) exit 0 ;; esac
exit 2
