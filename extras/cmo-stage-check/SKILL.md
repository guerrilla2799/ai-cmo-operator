---
name: cmo-stage-check
description: >-
  Use for "is this right for our stage", "stage check", "should we do X now". Tests a proposed
  program against the funding path, the motion, and the Not now list, and returns go, wait, or no
  with the reason. Do NOT use for the daily brief.
license: MIT
metadata:
  version: "2.0.0"
  short-description: "Extra: go, wait, or no on a program"
---

# Stage check

An extra. Copy this folder into `skills/` to enable it. It reads `skills/cmo-brief/references/stage-and-motion.md`, so `cmo-brief` must be installed. Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## Load

`company-context/identity.md`, `goals-and-priorities.md`, `preferences-and-constraints.md`, `ground-truth/one-number.md`, and `skills/cmo-brief/references/stage-and-motion.md`.

## Test the program

Ask for the program in one or two sentences, its cost in money and hours, and who would run it. Then answer each:

1. Funding path. Does it fit the section ticked in `goals-and-priorities.md`? For a profitable company, does it pay back inside the window? For a bootstrapped one, does it fit the quarterly budget?
2. Motion. Does it fit the contract size and buyer in `identity.md`?
3. Not now. Is it on the list, or close to something that is?
4. The One Number. How, specifically, does it change it, and by when would you see a signal?
5. Owner. Is there a person with the hours to run it?

## Verdict

- Go: all five hold. Give the success threshold and a kill date to set before it starts.
- Wait: it fits later. Name the signal that would make it a go.
- No: it fails the funding path, the motion, or the Not now list. Say which, and offer the nearest thing that would pass.

Write `workspace/outputs/YYYY-MM-DD-stage-check-SLUG.md`.

## Ends with

The verdict file. Reply with the verdict and the one-line reason.
