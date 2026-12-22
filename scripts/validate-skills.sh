#!/bin/sh
# Run every check in the repository. Needs Git, Python 3 and a POSIX shell.
# If Codex's Skill Creator validator is installed, it runs as well.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)

echo "== skills"
python3 -B "$root/scripts/check-skills.py"
echo "== installer and checker"
python3 -B "$root/scripts/acceptance.py"
echo "== mean-qa helpers"
sh "$root/skills/mean-qa/scripts/acceptance.sh"
echo "== safe-ops helpers"
python3 -B "$root/skills/safe-ops/scripts/acceptance.py"

validator=${SKILL_VALIDATOR:-${CODEX_HOME:-"$HOME/.codex"}/skills/.system/skill-creator/scripts/quick_validate.py}
if [ -f "$validator" ]; then
    echo "== Codex validator"
    for skill in "$root"/skills/*/; do
        printf '%s: ' "$(basename -- "$skill")"
        python3 -B "$validator" "$skill"
    done
elif [ -n "${SKILL_VALIDATOR:-}" ]; then
    echo "SKILL_VALIDATOR does not exist: $validator" >&2
    exit 2
fi
echo "All checks passed."
