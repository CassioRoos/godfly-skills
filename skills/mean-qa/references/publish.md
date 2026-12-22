# Local proof and authorized PR publication

Keep the complete sanitized report in the run directory. If the workspace is disposable, arrange a permitted persistent destination before its removal. A request to review a PR does not authorize publishing to it.

## 1. The run directory

- `scripts/start-proof.sh` creates it, writes PROOF.md, and adds `.proof/` to the repository's `.git/info/exclude`. It never edits `.gitignore`, so the PR diff stays clean. Never commit `.proof/`.
- One directory per run: `<project-root>/.proof/2026-11-05-1430Z-approve-guard/`. The script refuses to reuse a name. Reuse the same directory only while iterating on the same target the same day.
- Write each case into PROOF.md as it finishes, before the next case starts. A run cut short still leaves a readable report; its verdict reads `INCOMPLETE — stopped after TC-07`.
- Read the run window from the clock and the file times. Never estimate it afterwards.

## 2. The report

Keep the report markers in PROOF.md for the publishing helper. For an authorized publication, use only approved, sanitized content. If necessary, prepare a separate publication copy and preserve the complete local report.

````markdown
<!-- mean-qa:begin -->
## Verification (QA report)

**Verdict:** HOLD — a paid expense can be approved again (TC-04)
**Target:** PR #128 · **Head SHA:** 2e195b2 · **Environment:** staging
**Build under test:** api:v0.3.13 (commit 2e195b2), boot log "config v2"
**Run:** 2026-11-05 14:30–15:10 UTC · 12 cases: 9 ✅ pass, 2 ❌ fail, 1 ⛔ blocked

### Worst first
1. **A paid expense can be approved again.** Finance pays it twice in the next pay run. [TC-04](#tc-04)

### Gaps in the change
- **GAP-1 — …** (shape in gaps.md)

### Requirements trace
| AC | Criterion (quoted) | Cases | Status |
|---|---|---|---|

### How this was tested
<What was seeded, which flows ran in which order, what each phase tried to break, and what changed course. Three or four short paragraphs.>

### Results
| ID | Case | Expected | Result | Time | Evidence |
|---|---|---|---|---|---|
| TC-04 | Approve a paid expense | 409, row unchanged | ❌ fail | 0.03s | [TC-04](#tc-04) |

### Evidence

#### TC-04 — A paid expense can be approved again
**Expected:** 409, row unchanged. **Observed:** 200, status back to `approved`. **Oracle:** spec §3 "paid is terminal". **Why:** `approve()` writes the status with no guard on the current one. **Cost:** a double payment. **Head SHA:** 2e195b2.

<details><summary>TC-04 · ❌ fail · HTTP 200 in 0.031s</summary>

```bash
curl -sS -X POST -w '\nHTTP %{http_code} in %{time_total}s\n' -H "Authorization: Bearer $TOKEN" "$BASE/expenses/exp-7f21/approve"
```
```json
{"id":"exp-7f21","status":"approved","paid_at":"2026-08-07T09:14:02Z"}
```
```text
HTTP 200 in 0.031s
```
```text
$ psql -c "select id,status,paid_at from expenses where id='exp-7f21'"
exp-7f21 | approved | 2026-08-07 09:14:02+00
```
</details>

![TC-04: approve dialog at 390px, Confirm in frame](03-approve-dialog-390.png)

#### TC-09 — Unit tests of the approve guard
**Expected:** every named test passes. **Observed:** 4 of 4 pass, exit 0. Full output: [TC-09 raw output](#tc-09-raw-output). **Head SHA:** 2e195b2.

```text
$ go test -run 'TestApprove' ./expenses/...
--- PASS: TestApproveRefusesPaid (0.01s)
ok  	example.test/expenses	0.412s
exit=0
```

### Regression
| Gate | Command | Result |
|---|---|---|

### Coverage — not reached
| State or surface | Why not | What it leaves open |
|---|---|---|

### Residual risk
- <What a reader accepts, written as a consequence: "A full pay run was not exercised: the sandbox rejects the fixture card, so the settle path stops at authorisation.">

### Questions
- <Things the run could not settle, each with who can answer.>

### Assumptions
- <Assumptions that could change the verdict.>

### Raw output

#### TC-09 raw output
<details><summary>TC-09 · 312 lines</summary>

```text
<every line the command printed, in order>
```
</details>
<!-- mean-qa:end -->
````

These completeness rules apply to local evidence after sanitization. For a publication copy, include only approved material and disclose any omissions. Planning-only reports list proposed cases and expectations without invented evidence blocks.

1. **Every executed case gets an evidence block**, passes included. Count them. For blocked or skipped cases, record the reason and the missing coverage.
2. **Include the sanitized capture** for each executed case. Record the command, response, status, timing and relevant persistence or browser evidence. Label redactions and unavailable channels. Collapse long captures in `<details>`.
3. **Long output goes to Raw output, whole.** When a command prints more than about 40 lines, the evidence block keeps the signal lines verbatim and in order: requests, responses, assertions, test names, errors, warnings, failures and the exit line. The whole output goes under `### Raw output` as `#### <id> raw output`, linked from the block. Nothing is dropped; it only moves to the end.
4. **Order the evidence blocks by what a reviewer needs first:** ❌ fail, then ❔ unproven and ⛔ blocked, then the environment closest to production (production, staging, preview, local), then the regression gates. The body fills in this order, so the strongest proof and the screenshots stay in the body.
5. **Embed every screenshot** at the point it is evidence, healthy screens included. Before and after sit next to each other.
6. **A failed case is a ❌ row,** never a missing row.
7. **Omit a section only when it has nothing in it.** Coverage, residual risk and the regression gates are never empty on an executed run.
8. **Final content only.** No revision markers, no "updated", no changelog.
9. **One source line per paragraph.** GitHub renders a newline inside a paragraph as a line break.
10. **The deliverable never names this skill or its internal terms.** The reader wants the risk.

## 3. Put it on the PR

Check that authorization covers the named PR, material to share, uploads and intended body or comment writes. Preview their scope. If it covers only a subset, leave other actions pending. If the approved content cannot fit without unauthorized actions, stop before publishing and explain the gap. A previous unchanged approval remains valid.

Use supported authentication only. Recheck the current head, body and comment ownership before writing. Preserve unrelated content and stop on conflicting edits. If a write fails, inspect partial state before retrying.

GitHub rejects a PR body or comment over 65,536 characters. `scripts/pr-body.py` handles the split and proves nothing was lost.

1. **Fetch the current body:** `cd <run-dir>; mkdir -p pr; gh pr view <n> --json body -q .body > pr/current.md`
2. **Upload the screenshots.** Open each one first: GitHub has no way to delete an upload. Use the repo's uploader if it has one. Otherwise use `gh pr edit --attach` (gh 2.99.0 or later, write access to the repo, at most 50 files per call and 10 MB per image). It adds the images to the end of the PR body until step 5 replaces it, so continue to step 5 without a pause. Attach each file with its own name as alt text, then read the URLs back:

   ```bash
   set --; for f in [0-9]*.png; do set -- "$@" --attach "./$f#$f"; done
   gh pr edit <n> "$@"
   gh pr view <n> --json body \
     -q '.body | scan("!\\[([^\\]]+\\.png)\\]\\((https://[^)]+)\\)") | @tsv' > pr/images.tsv
   ```

   Check that `pr/images.tsv` has a line for every file. A failed call can still have uploaded some files: upload only the missing ones. Apart from those added images, the body must still match `pr/current.md`; any other difference is someone else's edit, so stop. If you stop before step 5, put `pr/current.md` back as the body, unless someone else has edited it since.

   If upload is not possible, mark the images `⛔ blocked` in the report and tell the user. Never publish a PR body that links local files, and never print, extract or paste a session token.
3. **Build the body and the overflow comments:**

   ```bash
   python3 <skill-dir>/scripts/pr-body.py --proof PROOF.md --pr-body pr/current.md \
     --images pr/images.tsv --root <absolute repo path> --sha <head-sha> --out pr/
   ```

   Leave out `--images` when the run has no screenshots. The script replaces the text between the markers and keeps the rest of the body. All report text stays in the body. The `####` blocks, evidence then raw output, fill the body in order; the rest go to `pr/comment-02.md`, `pr/comment-03.md`, …, each under the limit, and the body gets a pointer line where they left. A capture too big for one comment is split across several with its code fences and `<details>` re-opened. It replaces local image names with URLs, and the repo path with `<repo root>`. It exits non-zero if any line of the report is missing from the output, or if a local image has no URL.
4. **Write the comments first.** Update the existing evidence comments in place; create only the missing ones:

   ```bash
   gh api "repos/{owner}/{repo}/issues/<n>/comments" --paginate \
     -q '.[] | select(.body | startswith("<!-- mean-qa:evidence")) | [.id, (.body | split("\n")[0])] | @tsv'
   gh api -X PATCH "repos/{owner}/{repo}/issues/comments/<id>" -F body=@pr/comment-02.md   # exists
   gh pr comment <n> --body-file pr/comment-03.md                                      # new
   ```

   An old evidence comment the new run no longer needs gets its body replaced with `<!-- mean-qa:evidence superseded -->` and one line saying the current report is in the PR body. Never delete comments.
5. **Link them, then write the body.** Write `pr/links.tsv`, one `<comment number>\t<comment URL>` line per comment, and re-run step 3 with `--links pr/links.tsv`. The comments come out the same; the pointer lines now link them. Then `gh pr edit <n> --body-file pr/body.md`.
6. **Read it back.** Fetch the body and each comment. Check the verdict line, the case count and that every image URL loads. Report the PR link and the comment links in chat.

A new push that changes logic makes the previous proof stale. For any other push, keep the report pinned to its SHA; if publication is authorized, add one line naming the new head and why no new run was needed. For a new review, assess the current head from scratch. Replay earlier cases only if the user explicitly asks. After recording the fresh verdict, the publishing step may read the current PR body to preserve unrelated text and replace the report; it must not use old evidence to determine that verdict.

## 4. A repo's own QA contract wins on repo facts

A repo-local QA contract decides artifact locations, status words and safety limits for that repo. This skill decides method. When the two conflict, ask once, then offer to write the answer into the repo contract.

## 5. Defects worth tracking

When a repo tracks bugs, file one issue per distinct defect, not one per failed case. Reuse the ID when the same defect recurs.
