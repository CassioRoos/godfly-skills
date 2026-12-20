#!/bin/sh
# Check all installed-format directories using Codex's Skill Creator validator.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
validator=${SKILL_VALIDATOR:-${CODEX_HOME:-"$HOME/.codex"}/skills/.system/skill-creator/scripts/quick_validate.py}
if [ ! -f "$validator" ]; then
    echo "Set SKILL_VALIDATOR to the path of Skill Creator's quick_validate.py." >&2
    exit 2
fi

count=0
status=0
for skill in "$root"/skills/*; do
    [ -d "$skill" ] || continue
    count=$((count + 1))
    printf '%s: ' "${skill##*/}"
    python3 -B "$validator" "$skill" || status=1
done
if [ "$count" -eq 0 ]; then
    echo "No skill directories found." >&2
    exit 1
fi
exit "$status"
