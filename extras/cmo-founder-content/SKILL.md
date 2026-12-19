---
name: cmo-founder-content
description: >-
  Use for "draft a post for the CEO", "founder LinkedIn post", "ghostwrite this for the
  founder". Drafts in a named founder's voice from cited source material, then runs cmo-claims
  and cmo-voice. Do NOT use for company-voice copy.
license: MIT
metadata:
  version: "2.0.1"
  short-description: "Extra: founder posts from cited sources"
---

# Founder content

An extra. Copy this folder into `skills/` to enable it, along with `cmo-claims` and `cmo-voice`, which it depends on. Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## Inputs, before drafting

- Whose voice: a voice block in `company-context/communication-style.md`. If the founder has no block, stop and help write one from their real writing first.
- Source material: a transcript, talk, note, or post where the founder said the idea. A post with no source becomes a post in your voice with their name on it, and founders notice.
- The goal of the post: which pillar, which reader, and what that reader should do or think afterward.

List anything missing in one message and wait.

## Draft

1. Load the voice block, `identity.md`, `preferences-and-constraints.md`, `working-rules.md`, and unpromoted voice corrections.
2. Build the post on the founder's own sentences. Keep their phrasing where it's strong. Anything new you add must be something they'd stand behind, and gets marked `[NEW: check]` for the founder.
3. Write two openings and say which you'd pick and why.
4. Save to `workspace/outputs/drafts/YYYY-MM-DD-FOUNDER-SLUG.md` with a source list at the bottom: each claim or phrase, and where it came from.

## Gate

Run `cmo-claims` (external) and then `cmo-voice` with the founder's voice name. Both end with a fresh `cmo-judge` review on the final text. The draft is NOT SENT until the founder posts it.

## Ends with

The draft file plus both check files. Reply with the draft path, the opening you'd pick, and both verdict lines.
