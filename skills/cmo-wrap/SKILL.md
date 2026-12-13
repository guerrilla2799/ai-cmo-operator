---
name: cmo-wrap
description: >-
  Use for "wrap up", "end of session", "log that correction", "save state". Writes a dated
  STATE.md block and logs each correction with a C-NNNN ID, or records that there were none.
  Do NOT use for the monthly promotion (cmo-promote).
license: MIT
metadata:
  version: "2.0.0"
  short-description: "End-of-session state block and corrections"
---

# Wrap

The step that makes the system improve. Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## 1. Find the corrections

Go back through the whole session. A correction is any place the user changed, rejected, or redirected an output: a fact, a number, a tone, a format, a priority, a person's name, a step you skipped. Small ones count. The ones that feel too minor to log are the ones that repeat.

For each, draft one entry:

```text
## C-NNNN · YYYY-MM-DD · TOPIC
- Wrong: what the output did, specifically
- Rule: the standing rule, written so it applies next time without this session's context
- Applies to: which skills or outputs
- Source: session wrap
```

Topics: voice, claims, process, people, strategy, tools.

Show every drafted entry to the user in one message and ask them to confirm, edit, or drop each. When there were no corrections, say "No corrections this session" and confirm that with them too. An empty log for two weeks means nobody is reviewing the output, so the "none" gets recorded, not skipped.

## 2. Log them

1. Get the next ID: `python3 skills/cmo-health/scripts/health.py next-id`. Number the confirmed entries upward from it.
2. Insert them into `workspace/memory/CORRECTIONS.md` directly under the line `<!-- New entries go below this line`, newest first. Never edit or delete an older entry.

## 3. Write the state block

Insert a block at the top of `workspace/memory/STATE.md`, under the line `<!-- New blocks go below this line`:

```text
## YYYY-MM-DD · session
- Done: what shipped or was written, with file paths
- Decided: decisions made, and by whom
- Sent: only what the user confirmed went out
- NOT SENT: ITEM (since YYYY-MM-DD)
- Open: ITEM · OWNER · due YYYY-MM-DD
- Corrections: C-NNNN, C-NNNN (or: none this session)
- Next: the first thing to do next session, with the file it starts from
```

Rules for the block:

- Any external draft from this session is NOT SENT until the user says it went out. Carry forward NOT SENT items from the previous block with their original "since" date.
- Dates are absolute. Never "tomorrow" or "next week".
- "Next" names a file and an action. A fresh session should be able to act on it with nothing else.
- Status goes here only. Don't copy it into `company-context/current-projects.md`.

If `STATE.md` now has more than ten dated blocks, cut the oldest and paste it at the top of `workspace/memory/STATE-archive.md`, newest first.

## 4. Check

Run `python3 skills/cmo-health/scripts/health.py report`. If it raises flags, list them in one line each.

## Ends with

The updated `STATE.md` and `CORRECTIONS.md`. Reply with the correction IDs logged (or "none"), the Next line, and any health flag.
