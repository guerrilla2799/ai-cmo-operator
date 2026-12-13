# Data boundary

Your company's context, memory, and outputs live in `workspace/`, and git ignores that folder as a whole.

## What the gitignore protects

`/workspace/` in `.gitignore` means `git add -A` and `git commit -a` can't pick up your company files, so a push to your fork of this public repo doesn't publish them. Before release, a synthetic company whose files carried a marker string went through setup, a brief, a wrap, and a promotion. Afterward `git status` was empty, a dry-run `git add -A` staged nothing, and the marker appeared in no tracked file and no commit.

Setup runs `git check-ignore` right after it creates the workspace, and stops if git would track it, before any company data goes in.

The gitignore doesn't protect against `git add -f workspace`, a copied file, or a fork that edited `.gitignore`. If you version the workspace, do it as its own private repo (see [INSTALL.md](../INSTALL.md)).

## What the model sees

Whatever a session reads goes to the model under the terms of the Claude account you're signed into. The gitignore has nothing to do with that. If your company has its own Claude account (Team or Enterprise), run the AI CMO there, signed in as you, and not on a personal plan.

## Material that stays in the company's accounts

Some things shouldn't reach the AI CMO at all. Which ones depends on your company, but board materials, compensation, a customer's contract terms, and anything under NDA are common. List them in `tools-and-systems.md` under "Data the AI CMO may not see".

Setup asks for documents, a board update among them, before that list exists, so say what's off limits when it asks, and setup adds those items to the list. After that, the AI CMO won't ask you to paste anything on the list. Where it needs a fact from something on the list, it writes a placeholder like this and keeps going:

```text
[COMPANY-INSTANCE: Q3 renewal rate from the board deck]
```

Someone with access fills it in, inside the company's own tools.

## No API? Export it

A lot of marketing data lives in systems with no connector, or with one your IT team hasn't approved. Export the report you need and save it under `workspace/inputs/`, with the date in the file name (`2026-12-01-pipeline.csv`). Runs cite the file name as the source, so a number in a brief traces back to a dated export.

In my experience, a dated export is the route you'll use most. It also means you've looked at the data before the AI CMO uses it.

## Connectors

A connector gives the session live access to a system. Before you add one, decide whether the AI CMO needs to write to it or only read it. For most marketing systems it only needs to read. After adding one, ask the AI CMO to run the send gate check again, and see [architecture.md](architecture.md) for what that check can't see.
