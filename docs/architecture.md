# Architecture

The AI CMO is a folder of markdown files and five small Python scripts. When you open a session in the folder, Claude Code reads `CLAUDE.md`, which sends it to `OPERATOR.md`, and the skills tell it what else to load and what to write. Nothing runs between sessions unless you schedule it (see [scheduling.md](scheduling.md)).

## The three loops

| Loop | Skill | When | Writes |
|---|---|---|---|
| Run | `cmo-brief`, usually through `ai-cmo` | Whenever you want direction, or when you say "resume" | `workspace/outputs/YYYY-MM-DD-brief.md` |
| Wrap | `cmo-wrap` | End of every working session | A block in `memory/STATE.md`, entries in `memory/CORRECTIONS.md` |
| Promote | `cmo-promote` | Monthly, or whenever `cmo-health` raises PROMOTE_DUE | Dated standing rules in the context files, and the marker in `memory/CORRECTIONS-INDEX.md` |

A session that ends without a wrap loses its corrections, and next week's output only improves on this week's when they get logged.

## Why corrections have IDs

Every correction gets an ID (`C-0001`, `C-0002`) from `health.py next-id`. The index file records the last one promoted, as "Promoted through: C-0042". Runs load their mapped context files plus only the corrections above that marker, so the prompt stays small no matter how long the log gets.

v1's daily prompt loaded the last 30 days of corrections, and nothing ever promoted them. With a promotion marker keyed by date, the next promotion skips any correction logged after a morning promotion on the same day, and a second promotion that day can't tell which corrections the first one handled. IDs handle both cases, and `test_promotion_loop_by_id` in [tests/test_scripts.py](../tests/test_scripts.py) runs both.

`cmo-promote` shows its plan and waits for your OK before writing anything, because the context files shape every later run. If you hold back one correction, the whole batch stops, so "Promoted through" never advances past a correction you held back.

## What loads when

The load map in `OPERATOR.md` has every run load `identity.md`, `working-rules.md`, and the unpromoted corrections, and each task adds one to six more files. Nothing loads all eleven context files, because a prompt stuffed with context that doesn't bear on the task makes the output worse.

## Live state lives in one place

`memory/STATE.md` holds status, with the newest block on top. `company-context/current-projects.md` is only a list of projects and owners. At two of the companies I ran it with, the project list and the session log both carried status, and the project list was stale within a month. The wrap adds a block to `STATE.md` every session, so that file stays current.

## The checks

| Check | What enforces it | What it can't catch |
|---|---|---|
| Numbers, names, and quotes in a draft | `extract_claims.py` pulls money, percentages, multiples, counts, quotes, and names already in the register, and compares them to `ground-truth/claims-register.md`. Exit 1 means something isn't cleared. | Claims made in words ("doubled", "most customers", "nine sites"), names that aren't in the register yet, and whether a figure means what its register row says. The judge reads for those. |
| Banned terms | `banned_terms.py` reads the `banned-terms` block in `communication-style.md`. Exit 1 on a hit. | Tone, rhythm, a voice that's off without using a banned word. The judge reads for those. |
| Voice and claims, read as a whole | The `cmo-judge` subagent, in a fresh context with read-only tools | Anything the register and style file don't say. It judges against your files, so when they're thin it passes drafts it should flag. |
| Send tools | `ask` rules in `.claude/settings.json` | See below |
| Whether the system is working | `health.py report` | Whether the corrections are any good |

If `extract_claims.py` or `banned_terms.py` can't run (a permission prompt nobody answered, a missing Python), the draft is NOT CLEARED, even if the model checked it by hand.

## The judge

`.claude/agents/cmo-judge.md` is a subagent limited to Read, Grep, and Glob. It never sees the session the draft was written in. It returns `VERDICT: PASS` or `VERDICT: REVISE` with line-level findings, plus the label `review: independent (cmo-judge)`.

When no subagent is available (Codex, for one), the skill does the review itself and labels it `review: same-context`.

## The send gate, and where it stops

Rule one in `OPERATOR.md` says the AI CMO never sends, posts, or publishes. The `ask` rules turn that rule into a prompt for the tools named in `.claude/settings.json`. In a test on Claude Code 2.1.260, an `ask` rule held even when the session was started with that tool explicitly allowed.

The rules match tool names, so they cover the tools somebody thought to list. Four routes can get past them:

1. A send tool from a connector the rules don't name. `send_gate_check.py` lists connected tools whose names look like writes (send, post, publish, create, delete, and so on) and names any without a rule. Setup runs it, and you should run it again after you add a connector.
2. A shell command or CLI that sends. Name rules don't see what a Bash command does.
3. A tool whose name doesn't look like a write but sends anyway.
4. A session started in a mode that skips permission prompts, such as `--dangerously-skip-permissions`. The gate wasn't tested in that mode, so don't run the AI CMO in one.

`send_gate_check.py` reads the rules in `settings.json` and `settings.local.json`. It can't tell which mode a session runs in, so a clean result doesn't show the rules are in force.

The gate catches the common case, an agent reaching for the Gmail send tool because a draft looked finished. For the four routes above, you're the check, so read everything before it goes out.

## What's tracked and what isn't

`templates/`, `skills/`, `extras/`, `docs/`, and the root files are the product. `workspace/` holds your company's files, and git ignores it as a whole, so `git add -A` can't pick it up. [data-boundary.md](data-boundary.md) covers what the gitignore does and doesn't protect.
