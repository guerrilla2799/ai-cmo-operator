---
name: cmo-decision-memo
description: >-
  Use for "decision memo", "bundle these decisions", "what do I need from the CEO". Bundles
  open decisions into one memo with a recommendation each, whether it's reversible, and the
  cost of waiting. Do NOT use for daily priorities (cmo-brief).
license: MIT
metadata:
  version: "2.0.1"
  short-description: "Extra: bundled decision memo"
---

# Decision memo

An extra. Copy this folder into `skills/` to enable it. Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

Decisions sent one at a time stall. One memo with a recommendation on each gets answered.

## Load

`company-context/decision-log.md`, `team-and-relationships.md`, `goals-and-priorities.md`, the top three blocks of `memory/STATE.md`, and unpromoted corrections (`python3 skills/cmo-health/scripts/health.py unpromoted`).

## Build

1. List open decisions from the decision log's "Open decisions" table and from `STATE.md` Open items owned by the person this memo goes to. Confirm the list with the user.
2. For each decision:
   - The recommendation, first: "I'd do X."
   - Options, two or three, one line each.
   - Reversible or not. Reversible ones get a default: "If I don't hear back by DATE, I'll do X."
   - What waiting costs, in days or pipeline, with a source.
   - What the reader needs to decide, matching what `decision-log.md` says they want.
3. Order: blocking first, then by cost of waiting.
4. One page. A reply format at the end: one line per decision, approve or change.

## Check and save

Write `workspace/outputs/YYYY-MM-DD-decision-memo.md`. It goes to someone else, so run `cmo-claims` (internal audience unless it leaves the company) and `cmo-voice` on it. Mark it NOT SENT in `STATE.md` at wrap.

## Ends with

The memo file. Reply with its path and the decision count.
