# Capture — pin the build, run the case, keep the proof

## 1. Pin the target and the build

Resolve each fact in this order: repo config, then discovery, then one specific question. A guessed value tests the wrong thing and returns a confident green.

1. **Target.** A PR, a commit, the current diff, or a flow the user named. For anything but a flow, read the actual diff.
2. **Head SHA.** Pin every case to the running build. A push that changes logic makes the old report stale. Mark it `stale — ran on <old sha>`. Do not automatically replay the old cases. For any other push, keep the report pinned to its SHA and note the new head.
3. **Environment class.** `local`, `preview`, `staging`, `production`, or `unknown` (treated as production).
4. **URL.** Read it from the repo: dev scripts, framework config, `.env`, README. Never assume a port. For a PR, find the preview deploy in the checks or bot comments.
5. **Prove the running build is the head SHA.**
   - A preview: compare the deploy's commit or build id with the head SHA.
   - A cluster: a green deploy job means "image built", not "pods running it". Wait for the running revision to change and the pods to be ready.
   - A local dev server: confirm a marker from the diff (a changed string, a new element, a version stamp). A cached bundle looks identical to new code.
6. **Write the build line** into PROOF.md: `Build under test: api:v0.3.13 (commit 2e195b2), boot log "config v2"`. "Tested on staging" is not a build line.

If the running build is not the head SHA, stop and say so.

## 2. Check the harness before the first case

1. **The port is yours.** Before a port-forward, check nothing else listens there (`lsof -iTCP:<port> -sTCP:LISTEN`). After it starts, confirm it bound.
2. **The identity is right.** For a browser-visible change, confirm the logged-in user in the browser. Wrong account or logged out: stop and ask.
3. **Files can be written.** Save one throwaway response into the run directory, then list it. For a browser-visible change, save a throwaway screenshot too. A refused path is found now, not after twenty captures.
4. **CI on the head SHA ran what it claims.** Read the step logs, not only the check status. A step that prints "no files matched" or "skipped" passed without testing.

If the target is unreachable, distinguish a network problem from missing access, a service outage or a stale context using available diagnostics. Report any unresolved prerequisite. Do not infer a credential failure from connectivity alone.

## 3. The case folder

Every executed case gets one folder. Only create files that apply.

```text
cases/TC-04/
  request.sh      exact sanitized command, runnable as-is with auth from env vars ($TOKEN)
  steps.md        browser steps, instead of request.sh, for a UI case
  response.txt    literal response body, then status line and wall-clock time
  db.txt          direct read: the query and its literal output
  console.txt     browser console for this case
  network.txt     browser requests for this case, with statuses
  notes.md        expected, observed, result word, head SHA, UTC time, screenshot names
```

Screenshots live at the run-directory root, numbered in capture order (`03-approve-dialog-390.png`). `notes.md` names the screenshots that belong to the case.

`request.sh` never contains a secret. It reads auth from an environment variable the reviewer sets. It never repeats a harmful mutation by itself.

## 4. What proves what

| Claim | Evidence to capture |
|---|---|
| An endpoint behaves | The exact request, the literal response body, the status, the wall-clock time. Happy and adversarial cases alike. |
| A handler behaves, with no service running | An in-process probe: the probe source, the command that ran it, and its literal output. |
| A gRPC method behaves | The `grpcurl` call with its JSON payload, the literal reply, the status code and the time. |
| A durable effect happened | The direct read of the store: query and literal output. The API echo is not proof. |
| Something did not happen | The bounded query that came back empty, with its filter and time window. |
| Idempotency | The repeated request, plus a count showing one effect. |
| A worker or consumer did its job | Its own log lines, receipt → decision → write → ack, with correlation ids and UTC timestamps. A publish alone is not delivery. |
| A UI state | Screenshots before and after, plus console and network for that step. |
| A UI action saved data | The request the action sent (method, path, status) and the stored row, both named in `notes.md`. A success message is not proof. |
| A changed API response still works for its screens | The currently deployed frontend, or the oldest supported client, against the new response: the screen and a console with no new errors. |
| A layout change | Before and after at every width the change targets, at least one phone width and one desktop width, with the width in the filename. |
| Unit, integration, lint, build | The command, the pass count, the exit code, and the CI run link for the head SHA. |
| A negative case | The planted bad input and the exact refusal message. |
| A bug fix | Fail-to-pass: the same case on the old code (defect reproduced) and on the head SHA (refused). |
| Old versus new | One table with both results per case. |
| A staging run | Raw script output, pod log lines with timestamps, and the cleanup done. |
| Performance | Timings and the query plan, taken as below, with the data volume and the build. |

**Save full output before reducing it.** Capture the sanitized raw output, the command's exit status, and a rerun command on disk. Read the assertion result, relevant observed values, and evidence path first. Open more output only if it could change the verdict. Keep the full capture available for reporting.

**Let the assertion decide the case result.** State the expected result for the exact fixture and state before running the check. When the result can be checked mechanically, run a deterministic assertion and use its recorded result. A driver that only prints values has not passed an assertion. If the expectation is ambiguous or the evidence is missing, don't guess.

Curl with timing:

```bash
curl -sS -w '\nHTTP %{http_code} in %{time_total}s\n' -H "Authorization: Bearer $TOKEN" "$BASE/expenses/exp-7f21"
```

**No running service is not a reason to skip a case.** For authorized execution where local test edits are allowed, use an in-process check when feasible: an HTTP handler through the language's test server (`httptest` in Go, `supertest` in Node, the framework's test client in Python), a service function through its fakes. Do this before you mark a case `➖ not run`.

1. Write the probe as a temporary test file next to the code.
2. Run only that test, and capture the command and the literal output.
3. Copy the probe source to `cases/<id>/probe.<ext>`.
4. Remove only the probe you created. Compare Git status to the pre-run state and preserve unrelated changes.

Record missing prerequisites as blocked. Mark optional skipped cases not run and explain the coverage impact. Never substitute a local result for a deployed check.

**Databases.** Find the schema first; apps often use a named schema, and sibling services reuse table names. Production reads use a read-only transaction, a statement timeout and selective indexed access. Never run an unbounded scan.

**Performance.** Do this for a performance claim, and in PR verification for each endpoint the change adds or alters.

1. Time each read endpoint at least 10 times. Report min, median, p90 and max, with the environment and the data volume. Keep the outliers and look for each one in the server log before you call it noise.
2. Time a write on the runs its cases already need. Never repeat a write only to time it.
3. Read the plan of the query the code really runs, with the same bound parameters. A constant in place of a parameter can change the plan.
4. Small tables hide slow queries. A staging plan or timing never proves production speed. Without a confirmed production read, report the production claim as a gap. In production use plain `EXPLAIN`: `EXPLAIN ANALYZE` runs the query.

**False starts are evidence too.** A case that ran against the wrong build, port or identity stays in the report, labelled, with its cause.

## 5. Drive the browser

Skip this section when nothing the change does is visible in a browser.

1. **Pick a provider that saves files.** Use the browser the user named, else one whose screenshot call writes to a path (for example the Chrome DevTools MCP `take_screenshot` with `filePath`). A provider that only returns images into the conversation leaves no artifact. If no provider can save, record the gap.
2. **Hosts that block headless browsers** (a WAF in front of production) need a real, headed browser session.
3. **Loop:** observe the page → act → wait for the expected state → capture. A capture mid-transition proves nothing. Re-read element handles after every DOM change.
4. **Drive every state that hides regressions:** empty, loading, validation error, forbidden or failure, success. Capture the healthy screens too; they prove what was covered.
5. **Overlays are their own surface.** Open each modal, drawer and sheet, and drive its own error path with input the client-side check rejects.
6. **The DOM is not the screen.** A toast under a modal reads correctly in the DOM and is invisible. When a message can appear over an overlay, check what is on top (`document.elementFromPoint` at the message centre) and capture it.
7. **Widths.** Pin each width the change targets. Read `window.innerWidth` to confirm it applied. At every narrow width, open each dialog and capture it with its buttons in frame; a dialog wider than the phone hides its own Confirm.
8. **Capture the whole screen.** A full-page screenshot covers the document only. When the app scrolls inside a panel, the image is cut off with no error.
   1. Measure the height the screen needs:

      ```js
      () => innerHeight + Math.max(0, ...[document.scrollingElement, ...document.querySelectorAll('*')]
        .filter(e => e === document.scrollingElement || /auto|scroll/.test(getComputedStyle(e).overflowY))
        .map(e => e.scrollHeight - e.clientHeight))
      ```

   2. If it is more than `innerHeight`, emulate a viewport of the same width and that height, then check that the end of the content is in frame. A real window cannot grow past the display, so resizing it is not enough.
   3. Take a viewport screenshot, then restore the height. If the end never comes into frame (an endless list), capture the part under test and say what is left out.
9. **Open every screenshot you saved** before you cite or publish it. It must show the state its caption claims, at the labelled width, with nothing cut off or half-loaded, and no personal data. Otherwise retake it.
10. **Console and network after each meaningful step,** not once at the end. A clean screen over a failed request is a finding.
11. **Other identities and logged-out states** run in an isolated browser context. Never log the user out.
12. **Hand the browser back.** Clear viewport emulation, close the tabs you opened, restore any flag you changed. Do it even when the run failed.

## 6. Regression gates

Run the project's own gates yourself on the head SHA: typecheck, lint, unit tests, build, and the tests of the modules that import the changed code. Use an isolated checkout if another agent is editing the working tree. Record each gate as a case: command, pass count, exit code, and the log excerpt of any failure. Name pre-existing failures as pre-existing, with the main-branch run that shows them.

## 7. After the merge

When post-merge testing is requested and authorized, add an `After merge` section pinned to the merge SHA and the deployed version. Re-run the must-run cases there, and watch what the merge triggered (deploy, sync, migrations) until it settles.
