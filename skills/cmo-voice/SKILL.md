---
name: cmo-voice
description: >-
  Use for "check the voice", "does this sound like us", "voice check", "banned words". Runs
  banned_terms.py against communication-style.md, then a voice review by the cmo-judge subagent.
  Do NOT use for numbers, names, or quotes (cmo-claims).
license: MIT
metadata:
  version: "2.0.1"
  short-description: "Banned terms by script, voice by the judge"
---

# Voice

Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## 1. Set up

- The draft has to be a file. If the user pasted text, save it to `workspace/outputs/drafts/YYYY-MM-DD-SLUG.md` first.
- Name the voice: which block in `company-context/communication-style.md` the draft is written in. Ask if it isn't obvious.
- Load `communication-style.md` and unpromoted corrections tagged voice (`python3 skills/cmo-health/scripts/health.py unpromoted`).

## 2. Banned terms, by script

`python3 skills/cmo-voice/scripts/banned_terms.py DRAFT`

It reads the `banned-terms` block in `communication-style.md` and prints each hit with its line and column. Exit 1 means hits. Fix every one by rewriting the sentence, never by swapping in a synonym that does the same job.

Run the command on its own, with nothing chained after it, so a permission rule can match it. If the script can't run (a refused permission, a missing file, an error), the check can't pass. Record NOT CLEARED with the reason, whatever the review says. A scan by hand doesn't replace the script.

## 3. Voice, by review

If a subagent mechanism is available, spawn the `cmo-judge` agent with the draft path, mode `voice`, the voice name, and the path to `communication-style.md`. If none is available, review it yourself against the voice block, the locked messaging, and the standing rules, and label the result `review: same-context`.

## 4. Fix and re-check

Apply the fixes. Run the script again on the final text. If the wording changed beyond a few words, spawn a new `cmo-judge` on the final text, because a review describes the text it read.

## 5. Record

Write `workspace/outputs/checks/YYYY-MM-DD-SLUG-voice.md`: script hits and fixes, the judge's verdict line and findings, and whether the review was independent or same-context.

## Ends with

The check file. Reply with its path, the script's final exit code, and the judge's verdict line.
