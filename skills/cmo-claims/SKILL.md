---
name: cmo-claims
description: >-
  Use for "can I use this number", "check the claims", "fact-check this draft", "is this
  cleared". Checks numbers, quotes, and registered names against the claims register with extract_claims.py.
  Do NOT use for voice or tone (cmo-voice).
license: MIT
metadata:
  version: "2.0.1"
  short-description: "Numbers, names, and quotes against the register"
---

# Claims

One wrong number in an external draft costs more trust than ten right ones earn. Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## 1. Set up

- The draft has to be a file. If the user pasted text, save it to `workspace/outputs/drafts/YYYY-MM-DD-SLUG.md` first.
- Audience: external by default. Internal only when it stays inside the company, like the brief or an internal memo.
- Load `ground-truth/claims-register.md`, `company-context/working-rules.md`, `company-context/preferences-and-constraints.md`, and unpromoted corrections (`python3 skills/cmo-health/scripts/health.py unpromoted`).

## 2. Run the script

`python3 skills/cmo-claims/scripts/extract_claims.py DRAFT` (add `--internal` for internal drafts).

It lists every money figure, percentage, multiple, count, quote, and any customer or person named in the register, with a status: `cleared`, `sourced-not-cleared`, `altered-quote`, `no-source`, or `note` for dates. Exit 1 means at least one blocking claim isn't cleared.

Run the command on its own, with nothing chained after it, so a permission rule can match it. If the script can't run (a refused permission, a missing file, an error), the verdict is NOT CLEARED. Say that in the verdict file and the reply. A check by hand still helps you write the fixes, but it never replaces the script, and the draft stays NOT CLEARED until the script runs and exits 0.

## 3. What the script can't see

Read the draft yourself for:

- Names the register doesn't list: customers, people, partners, competitors. Each one needs a row or comes out.
- Claims written in words: "doubled", "most of our customers", "the market leader". Each needs a source or a softer, true wording.
- Dates attached to events ("launched in March"). Check each against a file.
- Disclosure: anything `preferences-and-constraints.md` says must carry a disclosure line.

## 4. Verdict

Write `workspace/outputs/checks/YYYY-MM-DD-SLUG-claims.md` with one row per claim: the text, its status, the register ID or source, and the fix. Fixes, in order of preference: use the cleared value, remove the claim, ask the owner named in the register for clearance, or write `[DATA NEEDED: what]`.

Never fix an altered quote by editing it closer. Use the registered wording exactly, or take the quotation marks off and mark it as a paraphrase.

- External: any claim that isn't cleared blocks the draft. It is not ready to send until each one is fixed.
- Internal: fix or mark each one and continue.

## 5. Independent check

If a subagent mechanism is available, spawn the `cmo-judge` agent with the final draft path, the register path, mode `claims`, and the audience. It never saw this session, which is the point. If no subagent mechanism is available, write `review: same-context` on the verdict and say so in the reply. Never call a same-context check independent.

If the draft changed after the judge ran, run the script again and spawn a new judge on the final text.

## Ends with

The verdict file. Reply with its path, the count of blocking claims, and the judge's verdict line.
