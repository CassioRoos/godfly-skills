# Archived skills

These skills are parked for reference and possible restoration. They are outside
`skills/`, so the README installation commands do not copy them.

## 2026-10 consolidation

Archived on 2026-10-03: `deep-dive`, `gauntlet`, `premortem-postmortem`, and
`spec-adr-builder`.

- The adversarial lenses (assumptions, alternatives, failure modes, devil's
  advocate, red/blue, premortem) now live inside
  [adversarial-review](../skills/adversarial-review/SKILL.md) as reference files.
  Each lens kept its measured lessons. Only the standalone
  `premortem-postmortem` is still archived here.
- `gauntlet` worked, but its LLM-judge step was too noisy to trust single
  verdicts (two judges scored identical text 25/100 apart). Skill testing moved
  to baseline-arm benchmarks with deterministic assertions.
- `deep-dive` and `spec-adr-builder` saw no use and are retired to keep the set
  small.

Restore one by moving it back to `skills/` and reviewing its links.

## Toolshed (deleted)

`toolshed` was deleted on 2026-12-22 because it is not in use. It has no copy
here; its last version is at commit `1f1460e`.

## UI proof

[ui-proof](ui-proof/SKILL.md) was archived on 2026-11-05. MeanQA now covers it:
real-browser driving, screenshots, console and network capture, and the PR
upload all live in mean-qa's `capture.md` and `publish.md`. One skill owns UI
evidence, so the two cannot drift apart.

## Installed copies

Installed copies do not depend on this repository. Archiving here does not
disable them. Move those copies outside the host's skill discovery directories.
