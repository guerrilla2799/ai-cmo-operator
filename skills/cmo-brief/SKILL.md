---
name: cmo-brief
description: >-
  Use for "what should I push on today", "daily brief", "morning brief", "what's the plan".
  Names the binding constraint and 3 to 5 actions tied to the One Number, flags NOT SENT items,
  and writes a dated brief file. Do NOT use to end a session.
license: MIT
metadata:
  version: "2.0.0"
  short-description: "Daily brief: binding constraint and 3 to 5 actions"
---

# Brief

What to push on today, written to a file. Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## Load, and only this

1. `company-context/identity.md`, `goals-and-priorities.md`, `preferences-and-constraints.md`, `working-rules.md`, `team-and-relationships.md` (for owners), and the "Data the AI CMO may not see" section of `tools-and-systems.md`.
2. `ground-truth/one-number.md`.
3. The top two blocks of `memory/STATE.md`.
4. Unpromoted corrections: `python3 skills/cmo-health/scripts/health.py unpromoted`.
5. `company-context/domain-knowledge.md` only when the constraint looks like Persona or Promise.
6. `references/stage-and-motion.md` in this skill's folder.

Inputs: any file the user names, files under `workspace/inputs/` dated within the last seven days, and connected tools the user points you to, read only. Don't ask for a paste of anything `tools-and-systems.md` lists as off limits.

Apply every standing rule in the loaded files and every unpromoted correction. They outrank this file.

## Write the brief

1. One Number. Read the value and its "As of" date. Older than 14 days, or missing: write `[DATA NEEDED: One Number, last value DATE]` and make getting it one of the actions. Never estimate it.
2. Binding constraint. Pick one of Persona, Problem, Promise, or Product, using the signals in `references/stage-and-motion.md`. One sentence of evidence, citing the file or input it came from. One P only, because changing two at once hides which one worked.
3. Actions, three to five. Each one:
   - starts with a verb and names an owner from `team-and-relationships.md`
   - says in one sentence how it changes the One Number
   - has a first step that takes under two hours
   - says what done looks like
   - fits the funding path and isn't on the "Not now" list
4. Waiting on someone. Every NOT SENT item from `STATE.md` with its age, and every open item due within seven days. For anything NOT SENT over seven days, ask: send it or kill it?
5. I'd say no to. One or two tempting things that don't fit, each with the reason.

Format:

```text
# Brief · YYYY-MM-DD

One Number: METRIC = VALUE as of DATE (SOURCE). Target TARGET by DATE.

## Binding constraint
P: why, with the source.

## Actions
1. TITLE
   - Owner:
   - Changes the One Number by:
   - First step:
   - Done looks like:

## Waiting on someone
- ITEM · NOT SENT since DATE (N days) · OWNER · send or kill?

## I'd say no to
- ITEM, because REASON

---
Read: FILES. Corrections applied: IDS or "standing rules only". Claims check: internal, N flagged.
```

## Save and check

1. Write `workspace/outputs/YYYY-MM-DD-brief.md`. If that file exists, use `-2`, `-3`.
2. Run `python3 skills/cmo-claims/scripts/extract_claims.py FILE --internal`. For every flagged number, add its source file in brackets or replace it with `[DATA NEEDED: what]`. A brief is internal, so flags get fixed or marked and the brief still ships. Record the count in the footer. If the script can't run, write "Claims check: NOT CLEARED, script did not run (REASON)" in the footer instead of a count. The brief still ships, but nobody should take its numbers as checked.
3. Reply with the file path, the binding constraint, and action 1, plus the NOT CLEARED line if the claims script didn't run. Nothing else.

## Ends with

`workspace/outputs/YYYY-MM-DD-brief.md` on disk.
