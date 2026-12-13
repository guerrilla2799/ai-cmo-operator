# AI CMO

Read `OPERATOR.md` before doing anything in this folder. It holds the rules, the three loops, and the load map.

Claude Code specifics:

- Skills load from `.claude/skills`, a link to `skills/`. Start with `/ai-cmo`.
- Independent reviews go to the `cmo-judge` subagent in `.claude/agents/`. Spawn it. Don't review a draft in the session it was written in.
- `.claude/settings.json` holds `ask` rules on send tools. Never add an `allow` rule for a tool that sends, posts, or publishes.
