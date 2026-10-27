# Source this file for a repository-relative maintenance shortcut.
# Preview/select explicit packages; no broad sync or destructive replacement.
typeset -g AGENTSKILLS_LIBRARY_SCRIPT="${${(%):-%N}:A:h}/skill_library.py"
agent-sync() {
  python3 "$AGENTSKILLS_LIBRARY_SCRIPT" "$@"
}
