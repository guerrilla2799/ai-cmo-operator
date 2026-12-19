---
name: cmo-health
description: >-
  Use for "is the AI CMO working", "health check", "how many corrections", "what's stale".
  Runs health.py for corrections per week, the unpromoted count, stale context files, and aging
  NOT SENT items. Do NOT use for the daily brief (cmo-brief).
license: MIT
metadata:
  version: "2.0.1"
  short-description: "Is the memory loop alive"
---

# Health

The number that says whether this is working is corrections per week. Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## Run

`python3 skills/cmo-health/scripts/health.py report` (add `--json` for a machine-readable copy). Exit 0 means no flags, 1 means flags, 2 means the workspace, a memory file, or `company-context/` is missing, or a memory file can't be parsed. If the script can't run at all, say so and stop. Don't count corrections by hand.

## Read it

| Signal | What it means | What to do |
|---|---|---|
| 1 to 10 corrections a week | Someone reads the output and the system is learning | Nothing |
| LOOP_DEAD, none in 14 days | Nobody is reviewing the output, or wrap is being skipped | Ask which. If wrap is skipped, run `cmo-wrap` at the end of today's session |
| HIGH_CORRECTIONS, over 10 in a week | The context files are out of date | Run `cmo-promote` now, then review the files the corrections point at |
| PROMOTE_DUE | Corrections are piling up outside the files runs load | Run `cmo-promote` |
| STATE_STALE | No session wrapped in over a week | Restate from the last block and ask what changed |
| STALE_CONTEXT | A context file hasn't been reviewed in 30 days | Name the files and offer to review one now |
| NOT_SENT_AGING | Drafts sitting for over a week | Ask, item by item: send it or kill it? |

## Save

Write `workspace/outputs/YYYY-MM-DD-health.md` with the report and the actions agreed.

## Ends with

`workspace/outputs/YYYY-MM-DD-health.md` holding the report and the actions agreed. Reply with the flags and the first action.
