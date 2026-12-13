# Wiring it to your systems

The AI CMO works without connectors, since setup reads the documents you point it to and everything after that can come from files you drop into `workspace/inputs/`. Add a connector when you find yourself exporting the same report every week.

Write down the route for each system in `workspace/company-context/tools-and-systems.md`. "We use HubSpot" doesn't tell the AI CMO whether it can read HubSpot, and it'll guess.

## Three routes

| Route | Good for | Watch for |
|---|---|---|
| A dated export in `workspace/inputs/` | CRM reports, ad platform exports, anything with no connector or an unapproved one | Stale data. Name files with the date so the brief can see their age. |
| A connector in Claude Code | Systems you check daily, like meeting notes, docs, or the calendar | Write access. Most marketing systems only need read. |
| A pasted note in the session | One-off facts | It's gone after the session unless the wrap logs it |

## Adding a connector

If you sign in with a Claude account, connectors you've enabled there show up in Claude Code too. You can also add an MCP server to the project with `claude mcp add`. Either way, check its tools before you rely on it, and connect read-only access where the system offers a choice.

Then ask the AI CMO to run the send gate check. It lists the new tools whose names look like writes and offers to add them to the `ask` rules in `.claude/settings.json`. Say yes to anything that sends, posts, shares, invites, or deletes.

Headless runs (`claude -p`) load connectors too as of Claude Code 2.1.260, though v1 said they couldn't.

## Meeting notes

Meeting notes are the input that pays off fastest, because they hold what was decided and what's waiting on whom. If your notes tool has a connector, point the brief at the last week of meetings. If it doesn't, export the week's notes to `workspace/inputs/` before your Monday brief.

## Using the context in other tools

The context files are plain markdown, so they work outside this repo too. You can attach `identity.md` and `communication-style.md` to a Claude Project or paste them into a custom instruction field. The loops, checks, and corrections only run in this folder, though. A copy of the files elsewhere goes stale the first time you promote a correction here.

v1's three wiring patterns (Claude Projects, an MCP resource, and system prompts) are in [v1/wiring/](v1/wiring/) as a design record.
