# Install

Install v2.0 by cloning the repo and opening Claude Code in the folder. Copying only the skills somewhere else leaves out the judge agent, the send rules, and the templates, so if you want only the skills, wait for the plugin version planned for v2.1.

## What you need

- Claude Code. v2.0 was tested on 2.1.260.
- Python 3.9 or later. The scripts use the standard library only, so there's nothing to `pip install`.
- git.

## Set it up

```bash
git clone https://github.com/guerrilla2799/ai-cmo-operator.git
cd ai-cmo-operator
claude
```

If Claude Code asks whether you trust the folder, say yes. The folder's `.claude/settings.json` holds the rules that put send tools behind a prompt.

Then type:

```text
set up my AI CMO
```

Setup creates `workspace/` and checks that git ignores it. Then it asks for any positioning doc, messaging doc, board or investor update you're cleared to share, or sales deck you have, because drafting your context from real documents beats an interview. It fills in five context files and your One Number from those, asking one question at a time for whatever the documents didn't cover. It checks your connected tools against the send rules, and it ends with your first brief.

At the end of the session, say "wrap up". From then on, start each session with "resume".

## Permission prompts

`.claude/settings.json` puts the five Python scripts the skills run in its `allow` list, but Claude Code may still ask before running each one, depending on your version and settings. Approve them. They read files inside this folder, and setup's script also creates `workspace/`.

If you deny one, the check it runs doesn't happen. If a claims or voice check didn't run, the skill marks the draft NOT CLEARED, so a denied prompt shows up in the output instead of slipping past.

In headless test runs on Claude Code 2.1.260 (`claude -p`, which is how a scheduled brief runs), the `allow` rules in `.claude/settings.json` didn't apply, so pass the rules each run needs with `--allowedTools` ([docs/scheduling.md](docs/scheduling.md)).

## Keep your workspace private, and backed up

`workspace/` holds your company's context, memory, and outputs. Git ignores it, so a normal commit leaves it out of your fork. That also means nothing backs the workspace up.

To version it, make it its own private repo:

```bash
cd workspace
git init
git add -A
git commit -m "AI CMO workspace"
```

Push it only to a private remote you control. The outer repo ignores `workspace/` as a whole, so the two repos don't interfere. Never run `git add -f workspace` in the outer repo.

## Updating

```bash
git pull
```

A pull never touches your workspace. When the CHANGELOG says a template changed, compare the new file in `templates/` with your filled-in copy in `workspace/` and carry over what you want by hand.

## Codex

Codex finds the skills through `.agents/skills`, a link to `skills/`. In a test on a fresh clone, Codex listed all seven core skills and ran `cmo-health`.

Codex doesn't read the `ask` rules in `.claude/settings.json`, so in Codex your approval mode is the send gate. Keep approvals on in this folder. Codex has no `cmo-judge` subagent either, and the skills in Codex do the review themselves and label it `review: same-context`.

## More than one company

Use one clone per company. See [docs/multi-company.md](docs/multi-company.md).

## Uninstall

Back up `workspace/` if you want to keep it, then delete the cloned folder.
