---
name: session-handoff
description: Write a concise handoff when the user wants another session or teammate to pick up a task, or asks for a handoff note. Covers the goal, verified state, relevant files, changes, failed attempts, and next action.
---

# Session handoff

Write for someone who has the project but has never seen the conversation. Deliver the note in chat unless the user gives a destination. Preparing a handoff ends with delivering the note.

Use the latest user direction and the available evidence. Check the relevant working copy, diff, or recorded results when available. Attribute intervening or unrelated edits correctly. Keep only details that change how the recipient would resume.

Use these six headings in order. A short “None” or “Unknown” is enough when appropriate.

1. **Goal** — Give the requested outcome, its completion condition, and constraints that affect the work.
2. **Current state** — Describe what works, what is incomplete or blocked, and the relevant verification result. Tie each check to the version or circumstances actually tested. Identify the checkout and local-only work when the recipient needs them.
3. **Active files** — List the few paths the recipient needs to open or preserve, with the role of each. Include relevant unchanged files.
4. **Changes made** — Summarize this session’s lasting changes and the reason for consequential choices. A trial that was reverted belongs under failed attempts.
5. **What failed and why** — Include failed attempts and unexplained observations, even when the diagnostic itself ran successfully.
   - **Unknown cause.** Name the check, then copy the recorded observation into a Markdown code span or block. Include both sides of a comparison. Before delivery, verify that each excerpt occurs character-for-character in the source, including punctuation. Put any labels you supply outside the excerpt. End the entry with “Cause unknown.” Omit speculation. If the observation is missing, write “Observation unavailable. Cause unknown.”
   - **Confirmed cause or ruled-out explanation.** Give the observation and cite the check that established the conclusion. If there are no failures or unexplained observations, write “None recorded.”
6. **Next steps** — Lead with the smallest action that moves the task forward. Include a working directory and command when known, or a precise question and decision owner when blocked. Write the actual command together with the directory where that runner worked, even when the session ended elsewhere. For example, a focused check run inside `ui/` as `pytest tests/test_menu.py -k opens` widens to `cd ui && pytest tests/test_menu.py` from the repository root. Say what the result would tell the recipient. If the goal is verified complete, say so and end there.
