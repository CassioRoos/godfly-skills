---
name: mean-qa
description: Design or run a QA campaign, verify a browser flow or staging build, or prepare PR verification from evidence. Skip routine build and unit test checks.
---

# MeanQA

Preserve local proof for every campaign. A QA request alone authorizes neither fixes nor publication. For a requested summary of existing proof, inspect that run without starting another. For a new review, start fresh. Reuse or replay previous cases only when explicitly requested.

## Scope and limits

- Run as one agent. Never launch other agents or split cases across them.
- Run at most two rounds per change, then report what is still open. A round is one pass over the planned cases. One retry of a suspected flake and a requested post-merge check are not extra rounds.
- Match the run to the request. For one named flow or check, run that case, save its evidence in PROOF.md and report. The requirements trace, gap review and regression gates are for campaigns and PR verification.
- If a change only touches tests, docs or CI, say `no logic change` and offer the smallest useful check. Run more only when the user still wants it. Config, dependency and migration changes count as logic.
- After a new push, start a fresh review only if the push changes logic. Otherwise keep the report pinned to its SHA and add one line naming the new head and why no new run was needed.

## Start before probing

Honor the requested artifact location. Otherwise use the project under test. Before tests or service probes, create the run and read back the returned PROOF.md.

```sh
sh <skill-dir>/scripts/start-proof.sh <project-root> <slug> <environment> <head-sha>
```

Use `unknown` for missing metadata. Keep `.proof/` private, confirm it is excluded from Git and never commit it. Preserve earlier runs. If creation fails, report the blocker and stop probes until a permitted persistent location works.

## Select the work

- **Plan.** Trace acceptance criteria against the diff with [gaps](references/gaps.md). Design cases with [attack](references/attack.md). Prioritize dependency failures, harm in both directions, invariants and irreversible effects. For planning only, mark every case not run and finish with `DESIGNED — NOT RUN`. No running deployment is required to plan.
- **Execute.** Follow [capture](references/capture.md) for build identity, harness checks and evidence. Pin the revision under test. Define expected results and failure conditions first. Use deterministic assertions where possible. A value printed without a check proves no pass. Cover mandatory cases before optional exploration. Explore at most one additional material risk within budget. Disclose any skipped checks.
- **Record.** Before continuing to the next case, save its stable ID, inputs, expected and observed results, timing, decisive evidence and links to sanitized files in `cases/<id>/`. Keep full relevant sanitized captures on disk. Record bounds, redactions and gaps. Preserve passing, failed and interrupted work. See [report structure](references/publish.md#2-the-report) when formatting.
- **Publish only with authorization.** A PR's existence grants no permission to upload, edit or comment. Follow [publishing](references/publish.md) only for authorized destinations and actions. Never expand authorization to cover overflow comments or images. Keep local proof even if publication is blocked.

## Status words

Use these states in the proof and any authorized publication.

| Case result | Meaning |
|---|---|
| `✅ pass` | Ran. The observation matched the expectation. The artifact is retained. |
| `❌ fail` | Ran. The observation broke the `Fails if` condition. The artifact is retained. |
| `⛔ blocked` | Could not run. The block names the missing prerequisite. |
| `➖ not run` | Designed only, or skipped. The block says why. |
| `❔ unproven` | Ran, but no artifact was retained. Never counted as a pass. |

| Verdict | When |
|---|---|
| `IN PROGRESS` | Set by start-proof.sh. Replaced at the end. |
| `SHIP` | All required cases passed with evidence. No case failed. No gap blocks the merge. |
| `HOLD` | A case failed with real harm, or a gap blocks the merge. |
| `CONDITIONAL` | No failure causes real harm, but a minor failure or a named check is still open. The verdict line names it and who closes it, for example a post-merge case. |
| `INCOMPLETE — stopped after <id>` | The run ended before the must-run cases finished. |
| `BLOCKED` | No case could run. The verdict line names the prerequisite. |
| `DESIGNED — NOT RUN` | Planning only. |

A stakeholder can accept a risk. Record the acceptance under the verdict with the responsible role, date and reason. It never changes the verdict.

## Findings and safety

- Separate observed defects, missing coverage and open policy questions. Cite the expected behavior and the consequence of each deviation. Rule out harness errors first. Include a positive control where applicable. For an authorized fix, reproduce the failure before and repeat the case afterward.
- Retain supported intermittent failures with attempt counts. Never repeat irreversible effects for stronger evidence. Explain the mechanism when known and state what remains unknown.
- Treat unknown environments as production. Production reads require user confirmation before the first read and must remain bounded and read-only. Mutations require authorized synthetic targets. Stay within tenant and account boundaries. Never use real money.
- Redact before displaying or saving anything, including screenshots. Never record credentials, cookies, tokens or personal data. Preserve the user's browser, settings and sessions. Clean up only resources created for this run and report anything left running.
- Ask when a consequential decision remains unresolved. Record unanswered questions. During execution, mark dependent checks blocked. During planning, keep all cases marked not run.

## Finish

Reconcile each executed case with its proof block, files and image links. Record the actual end time, verdict, findings, remaining gaps and residual risk. Mark interrupted work incomplete when possible. An abandoned IN PROGRESS report is incomplete. For authorized publication, read back each changed item and verify uploaded links. Give the user the local proof path, results and untested scope, plus any verified PR links.
