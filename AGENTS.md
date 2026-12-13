# AI CMO

Read `OPERATOR.md` before doing anything in this folder. It holds the rules, the three loops, and the load map.

Codex specifics:

- Skills load from `.agents/skills`, a link to `skills/`.
- Codex doesn't read the `ask` rules in `.claude/settings.json`. Your approval mode is the only thing standing between a draft and a send tool, so keep approvals on in this folder.
- The `cmo-judge` subagent is defined for Claude Code. When a skill asks for it here, do the review yourself and label it `review: same-context`.
