#!/bin/zsh
set -euo pipefail
SCRIPT_DIR="${0:A:h}"
exec python3 "$SCRIPT_DIR/skill_library.py" generate --client cursor "$@"
