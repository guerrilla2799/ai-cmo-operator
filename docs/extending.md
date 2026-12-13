# Extending it

## When to add anything

Wait until the brief is in daily use, which for most people means two weeks of reading it every morning and wrapping every session. If `cmo-health` shows corrections coming in every week and no HIGH_CORRECTIONS flag, the core is working and you've earned an extra. If it shows zero, adding a skill won't fix that. Get the wrap running first.

v1 shipped about twenty skill specs at once, and the versions of those skills I ran with three companies wrote two output files in six months, so start with one extra.

## Turning on an extra

The four extras in `extras/` are written to the same standard as the core and pass the same frontmatter validator (see "Checking it loads" below). They've had lighter testing, which is why they start switched off.

| Extra | What it does | Needs |
|---|---|---|
| `cmo-decision-memo` | Bundles open decisions into one memo with a recommendation, the cost of waiting, and whether each is reversible | `decision-log.md`, `team-and-relationships.md` filled in |
| `cmo-founder-content` | Drafts a post in a named founder's voice, then runs the claims and voice checks | A voice block for that founder in `communication-style.md` |
| `cmo-competitive` | Scans named sources for competitor changes and writes a digest | A competitor list in `domain-knowledge.md` |
| `cmo-stage-check` | Tests a proposed program against your funding path, motion, and "Not now" list, and says go, wait, or no | `cmo-brief`, for its reference file |

To turn one on, copy its folder into `skills/`:

```bash
cp -R extras/cmo-decision-memo skills/
```

Start a new session so Claude Code picks it up. `git status` will show the copy as an untracked folder under `skills/`. That's fine, because it holds no company data. Commit it to your fork or leave it untracked.

## Writing your own skill

Put it in `skills/<name>/SKILL.md`. Both `.claude/skills` and `.agents/skills` point at `skills/`, so Claude Code and Codex find it with no extra wiring.

The frontmatter allows five keys (`name`, `description`, `license`, `allowed-tools`, and `metadata`), and `name` must match the folder name. Write the description as a block scalar of 150 to 250 characters. Put the trigger phrases first, then what it does, then a "Do NOT use for" line naming the skill it could be confused with. Trigger phrases go first because Codex keeps the start of a description when it cuts a long one.

Prefix the name with `cmo-` so it can't collide with a skill you already have elsewhere.

In the body, list exactly what to load and say what file the skill writes. Every skill in this repo ends with a file on disk. If the skill makes anything that leaves the company, run it through `cmo-claims` and `cmo-voice` and hand the final text to the `cmo-judge` subagent.

Keep company data out of the skill. Paths point into `workspace/`, and nothing about your company goes in the skill file itself, because `skills/` is tracked.

## Adding a script

When code can do the check, write a script. A script that exits 0 or 1 holds up better than an instruction the model can skip. Use the Python standard library only, target 3.9, and follow the exit codes the other scripts use, which are 0 for clean, 1 for findings, and 2 for a usage error. If the skill depends on the script, have it say what happens when the script can't run. In this repo, a draft whose check couldn't run isn't cleared.

Add a test to `tests/test_scripts.py` and run `python3 -m unittest discover -s tests`.

## Checking it loads

```bash
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/<name>
```

Codex installs that validator, so if you don't use Codex, check the frontmatter rules above by hand. Then start a fresh Claude Code session in the folder, ask something the skill should handle, and check that the skill answered. If a different skill answered, or none did, rewrite the trigger phrases at the start of the description.
