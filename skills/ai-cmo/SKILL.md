---
name: ai-cmo
description: >-
  Use for "set up my AI CMO", "resume", "where are we", or when unsure which cmo- skill fits.
  Runs first-run setup, restates state, checks the send gate, and routes to brief, wrap or
  promote. Do NOT use for drafting copy.
license: MIT
metadata:
  version: "2.0.0"
  short-description: "Setup, resume, and routing for the AI CMO"
---

# AI CMO

The front door. A session starts here, by name or with "resume". Script paths (`skills/...`) are relative to the repo root. Company files (`company-context/`, `ground-truth/`, `memory/`, `inputs/`, `outputs/`) live in the workspace, which is `workspace/` unless `AI_CMO_WORKSPACE` says otherwise.

## Step 0, every time

1. If `workspace/memory/STATE.md` doesn't exist, or has no dated block yet (a `## YYYY-MM-DD` heading), setup hasn't finished. Go to Setup. The first wrap writes that block, so a setup that stopped partway runs again, git check included.
2. Otherwise run `python3 skills/cmo-health/scripts/health.py report` and keep its flags for the restatement.

## Setup (first run)

1. Run `python3 skills/ai-cmo/scripts/init_workspace.py`. If it exits 1, STOP and show the user its warning. Git would track the workspace, or couldn't confirm it won't, and the script copied nothing. Don't create the files by hand. The workspace will hold company data, so setup waits until the script exits 0.
2. Ask first: "Do you have a positioning doc, a messaging doc, a board or investor update you're cleared to share, or a sales deck I can read?" If the user says some material is off limits, don't read it, and list it in `workspace/company-context/tools-and-systems.md` under "Data the AI CMO may not see". Drafting the files from real documents and having the user correct them beats an interview. Read what they point to.
3. Fill these six, asking one question at a time for whatever the documents didn't answer. On a rerun, skip any file whose `Last reviewed` line already has a date.
   1. `workspace/company-context/identity.md`: company, what it sells, buyer, stage and funding, and motion.
   2. `workspace/ground-truth/one-number.md`: metric, definition, value, date, source. If they don't know the current value, write `[DATA NEEDED]`. Never estimate it.
   3. `workspace/company-context/goals-and-priorities.md`: tick the funding path and write the "Not now" list.
   4. `workspace/company-context/communication-style.md`: at least the company voice, then walk the starter banned-terms list with them.
   5. `workspace/company-context/preferences-and-constraints.md`: disclosure and pricing rules.
   6. `workspace/company-context/team-and-relationships.md`: at minimum, who approves external copy.

   Set `Last reviewed: YYYY-MM-DD` on each file you filled. Leave the other files as they are. The health check lists them as stale until someone reviews them, which is the reminder.
4. Send gate. List every MCP tool available to you in this session by its full name. Run `python3 skills/ai-cmo/scripts/send_gate_check.py TOOL TOOL ... --suggest`, passing the names as arguments. Show the NOT COVERED list. Offer to add those names to `permissions.ask` in `.claude/settings.json` and edit only on a yes. Then state the limit in one sentence: a shell command, a CLI, or a server not on the list can still send, so the human review step stays.
5. Run `cmo-brief` for the first brief.
6. At the end of the session, run `cmo-wrap`.

## Resume

Triggered by "resume", "where are we", or the start of a working session.

1. Read the top block of `workspace/memory/STATE.md` and the health report from Step 0.
2. Restate in five lines or fewer: the last session's date and what shipped, what is NOT SENT and for how long, open items due within seven days, the unpromoted correction count, and any health flag.
3. Run `cmo-brief` unless the user asked for something else.

## Routing

| The user wants | Skill |
|---|---|
| What to do today, priorities, a plan | `cmo-brief` |
| To end the session, log a correction, save state | `cmo-wrap` |
| The monthly memory review | `cmo-promote` |
| To check numbers, names, quotes, or clearance | `cmo-claims` |
| To check voice or banned words | `cmo-voice` |
| To know whether the system is working | `cmo-health` |
| To re-check send tools after adding a connector | Setup step 4 only |
| A decision memo, founder content, a competitive scan, a stage check | An extra. Say which one, and that enabling it means copying `extras/NAME/` into `skills/` (see `docs/extending.md`) |

## Before anything leaves the company

Every external draft goes through `cmo-claims` and `cmo-voice`, and the final text gets a fresh review from the `cmo-judge` subagent. The draft is marked NOT SENT in `STATE.md`. The AI CMO never sends, posts, or publishes.

## Monthly

If the health report raised PROMOTE_DUE, say so in the restatement and offer `cmo-promote`.

## Ends with

Setup ends with the filled files, the send gate result, and the first brief file. Resume ends with the brief file, or the file the routed skill wrote.
