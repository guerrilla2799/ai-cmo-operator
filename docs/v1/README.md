# v1 design record

**Design record from June 2026. Not the recommended build. See [CHANGELOG](../../CHANGELOG.md).**

These are the v1 files, kept so the links in Stack & Scale Issue 42 still land somewhere and so you can see what changed. Don't build from them. The scheduled stack they describe never ran in the field, and the modes barely did ([field-notes.md](../field-notes.md)).

| File | What it was |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design for the cron, Postgres, and dashboard build |
| [BUILD_PROMPT.md](BUILD_PROMPT.md) | The full build prompt for Claude Code or Replit Agent |
| [MCP_CONFIG.md](MCP_CONFIG.md) | Connector wiring for the scheduled jobs |
| [VALIDATION_CHECKLIST.md](VALIDATION_CHECKLIST.md) | Four assumption checks to run before building |
| [WEEK_1_SCOPE.md](WEEK_1_SCOPE.md) | The week 1 build plan |
| [operator/](operator/) | Backup, cost control, kill switch, and success metrics for the scheduled stack |
| [wiring/](wiring/) | Three ways to attach the context files to AI tools |
| [skills/](skills/) | The v1 skill specs and their index |

`company-context/` and `CORRECTIONS-template.md` aren't here, because `templates/` at the repo root replaced them. I wrote the v2 templates from scratch instead of editing v1's.

The repo exactly as it stood at v1 is in the git history, at the last commit before v2.

A few things in these files are now wrong, beyond the architecture:

- They say headless `claude -p` can't load MCP connectors. It can, as of Claude Code 2.1.260.
- They hardcode model IDs that have since been replaced.
- The skill specs use a flat `skills/*.md` layout with custom frontmatter that neither Claude Code nor Codex loads as skills.
