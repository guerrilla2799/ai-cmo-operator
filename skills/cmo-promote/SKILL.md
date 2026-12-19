---
name: cmo-promote
description: >-
  Use for "promote corrections", "monthly memory review", "fold corrections into context".
  Writes unpromoted C-NNNN corrections into the context files as dated standing rules and
  advances the index marker. Do NOT use for logging (cmo-wrap).
license: MIT
metadata:
  version: "2.0.1"
  short-description: "Monthly: corrections into context files"
---

# Promote

Corrections only change behavior once they live in the files every run loads. This skill writes them there, once a month or when the health check raises PROMOTE_DUE. Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## 1. What's waiting

Run `python3 skills/cmo-health/scripts/health.py unpromoted`. It prints every correction above the `Promoted through:` marker in `memory/CORRECTIONS-INDEX.md`, oldest first.

If it says "Nothing to promote", report that and stop. Running this skill twice in a row changes nothing, and that is the expected result.

## 2. Plan

Every correction in the list gets exactly one action:

| Action | When | Where it goes |
|---|---|---|
| promoted | It's a rule that should hold from now on | The context file it belongs in, see the map below |
| merged | An existing standing rule already says it | Add the ID to that rule's citation |
| retired | A one-off that no longer applies | Nowhere. The reason goes in the index |

Target map: voice and wording go to `communication-style.md`. Sourcing, checking, and process go to `working-rules.md`. People go to `team-and-relationships.md`. Things to never do go to `preferences-and-constraints.md`. Market and product facts go to `domain-knowledge.md`. Priorities go to `goals-and-priorities.md`. How decisions get made goes to `decision-log.md`.

Rewrite each promoted rule so it stands alone: one or two sentences, no reference to the session it came from.

Show the plan as one table (ID, action, target file, rule text) and wait for the user's OK. These files shape every later run, so nothing is written before the OK. If the user wants to hold one back, stop the whole run. The marker only advances past a complete batch, so a held correction can't be skipped.

## 3. Apply

1. For each promoted rule, append to the `## Standing rules (promoted)` section of the target file: `- RULE (C-NNNN, promoted YYYY-MM-DD)`.
2. For each merge, add `C-NNNN` to the existing rule's parenthesis.
3. Update `Last reviewed:` in each file you changed.
4. In `memory/CORRECTIONS-INDEX.md`, add one table row per correction, then set `Promoted through:` to the highest ID in this batch and `Last promotion:` to today.
5. Leave `CORRECTIONS.md` untouched. The history explains the rules.

## 4. Verify

Run `python3 skills/cmo-health/scripts/health.py unpromoted --count`. It must print `0`. If it doesn't, a correction was logged during this run. Say so, and leave it for the next promotion.

## Ends with

The changed context files and the updated index. Reply with the files changed, counts per action, and the new marker.
