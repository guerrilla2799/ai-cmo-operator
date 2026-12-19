# Scheduling the brief

Don't schedule anything for the first two weeks. Run the brief by hand each morning and the wrap at the end of each session. A brief that shows up on its own is easy to skip, and a skipped brief gets no corrections, so the correction log stays empty. v1 started with the schedule. At its first install the scheduled jobs never wrote an output file, and the correction log didn't grow in its first month ([field-notes.md](field-notes.md)).

After two weeks of daily use, if you open the brief every morning anyway, scheduling it saves you a step.

## What to schedule

Schedule the brief and nothing else. Wrap needs you there to confirm each correction, and promote waits for your OK before it writes.

## The command

This is the one command tested, once, on Claude Code 2.1.260 against a synthetic company. It wrote `workspace/outputs/YYYY-MM-DD-brief.md` and exited 0.

```bash
cd /path/to/ai-cmo-operator
claude -p "/ai-cmo brief" \
  --permission-mode acceptEdits \
  --allowedTools "Bash(python3 skills/cmo-health/scripts/health.py:*)" \
                 "Bash(python3 skills/cmo-claims/scripts/extract_claims.py:*)"
```

In headless test runs, the `allow` rules in the project's `.claude/settings.json` didn't apply, so every script call needed approval and nobody was there to give it. Passing the brief's two script rules with `--allowedTools` fixed it, and the command needs both.

The `ask` rules do still apply in headless runs. A send tool with an `ask` rule gets refused, because there's no one to answer the prompt.

Pass every flag explicitly instead of relying on defaults. Headless defaults have changed between Claude Code releases, and a job that stops working sends no error, so you'd only notice when the briefs stop showing up.

## Wrapping it in cron or launchd

I tested the command above, not this cron wrapper, so check its first few runs by hand.

```cron
30 7 * * 1-5 cd /path/to/ai-cmo-operator && /full/path/to/claude -p "/ai-cmo brief" --permission-mode acceptEdits --allowedTools "Bash(python3 skills/cmo-health/scripts/health.py:*)" "Bash(python3 skills/cmo-claims/scripts/extract_claims.py:*)" >> workspace/outputs/cron.log 2>&1
```

Cron runs with almost no environment, so use the full path to `claude` (`which claude` tells you), and check that the account Claude Code is signed into works from a cron job on your machine before you rely on it. The log lands in `workspace/`, so it stays out of git.

On a Mac, cron jobs don't run while the machine sleeps. launchd catches up after wake, which makes it the better choice for a laptop.

## Check it's working

Each weekday morning there should be a new brief in `workspace/outputs/`. Its footer says which corrections it applied and how many claims it flagged. If the footer says "script did not run", the `--allowedTools` flags are wrong or missing.

Then read it, correct it, and wrap at the end of the session, the same as a hand-run brief.

## Not in v2.0

Claude Code's cloud scheduled tasks are untested here and deferred to v2.1, because GitHub won't let you make a private fork of a public repo and a cloud run has nowhere to keep `workspace/` between runs.
