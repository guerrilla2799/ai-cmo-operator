---
name: cmo-competitive
description: >-
  Use for "competitive scan", "what are competitors doing", "update the battlecard". Reads
  named sources for net-new competitor changes, rates each for relevance, and writes a digest
  with positioning implications. Do NOT use for positioning work.
license: MIT
metadata:
  version: "2.0.1"
  short-description: "Extra: competitor changes digest"
---

# Competitive scan

An extra. Copy this folder into `skills/` to enable it. Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## Load

`company-context/domain-knowledge.md` (the competitor blocks), `communication-style.md` (locked messaging and competitor framing), the last digest in `workspace/outputs/` if one exists, and unpromoted corrections.

## Scan

1. Sources: the competitors' sites, changelogs, pricing pages, press pages, and leadership posts, plus anything the user names. Use web search if it's available. If not, ask the user to paste or save what they have under `workspace/inputs/`.
2. Keep only changes that are new since the last digest: launches, pricing changes, new segments, new messaging, key hires, funding, partnerships.
3. Every change gets a link or a file and a date. No source, no entry.

## Rate and write

For each change:

- Relevance: high (changes a deal this quarter), medium (changes messaging or a battlecard), low (worth knowing).
- What it means for your positioning, in one or two sentences, measured against the locked messaging.
- The action, if any, with an owner.

Write `workspace/outputs/YYYY-MM-DD-competitive.md`: high relevance first, then medium, low ones as a list. When a change affects a competitor's block in `domain-knowledge.md`, propose the edit and make it only on the user's OK.

Anything that leaves the company, such as a battlecard for sales, goes through `cmo-claims` first.

## Ends with

The digest file. Reply with its path and the high-relevance changes.
