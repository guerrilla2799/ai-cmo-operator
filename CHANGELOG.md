# Changelog

## 2.0.1 (December 2026)

Wording fixes, no behavior change.

- The healthy-range text said 2 to 5 corrections a week, but `cmo-health` flags only above 10 in 7 days or none in 14. The docs and the script's printed note now say what the flags do.
- Counts are pinned to the dates they were taken: "first month" in place of "34 days", and "through December 12" and "counted December 13" in place of "by December".

## 2.0.0 (December 2026)

A rewrite around what ran in six months of use with three companies. [docs/field-notes.md](docs/field-notes.md) has the evidence behind each change.

### Removed

- The scheduled stack (seven cron jobs, a sixteen-table Postgres database, a React dashboard, and a 7am email). It never ran in the field. The design is kept in `docs/v1/`.
- About twenty skill specs, replaced by seven core skills and four opt-in extras. The specs are kept in `docs/v1/skills/`.
- Hardcoded model IDs.
- The claim that headless `claude -p` can't load MCP connectors. It can, as of Claude Code 2.1.260.
- `company-context/` and `CORRECTIONS-template.md` at the repo root, replaced by `templates/`.

### Added

- Seven skills in the current format (`skills/<name>/SKILL.md`), found by Claude Code through `.claude/skills` and by Codex through `.agents/skills`. Both are links to `skills/`.
- The wrap loop (`cmo-wrap`), which writes a status block and logs corrections with IDs at the end of each session.
- The promote loop (`cmo-promote`), which writes corrections into the context files and records how far it got. You run it monthly, or whenever `cmo-health` raises PROMOTE_DUE, and each AI CMO run after that loads only corrections not yet promoted.
- `templates/` for the blank files, and a gitignored `workspace/` for your company's copies. Setup checks the workspace right after creating it and stops if git would track it, before any company data goes in.
- `working-rules.md`, an eleventh context file covering how to source, check, and record.
- `memory/STATE.md` for live status, so `current-projects.md` only lists projects.
- `ground-truth/one-number.md` and `ground-truth/claims-register.md`. A number missing from them becomes `[DATA NEEDED]` instead of an estimate.
- Three check scripts with exit codes (`extract_claims.py`, `banned_terms.py`, and `health.py`), plus `init_workspace.py` and `send_gate_check.py`. Python standard library only.
- The `cmo-judge` subagent, a read-only reviewer that never sees the session a draft was written in.
- `ask` rules on common send tools in `.claude/settings.json`, and a setup check that lists connected write tools with no rule.
- A funding path in `goals-and-priorities.md` (venture, profitable, or bootstrapped). The brief reads the guidance that matches.
- Tests for the scripts in `tests/`.
- `INSTALL.md`, and `docs/` with architecture, field notes, scheduling, data boundary, multi-company, wiring, and extending.

### Changed

- The runtime. Everything runs in your Claude Code session when you ask. Scheduling the brief is optional, for after two weeks of daily use, and `docs/scheduling.md` covers it.
- `OPERATOR.md`, rewritten as the rules, the three loops, and the load map.
- `BUILD_PROMPT.md` is now a stub that points to setup. The full v1 prompt is in `docs/v1/`.
- `EVALUATION_TESTS.md` leads with the corrections-per-week health metric, ahead of the three original tests.

## 1.0.0 (June 2026)

First release, published with Stack & Scale Issue 42. A design for an AI VP of Marketing running on scheduled jobs, Postgres, and a dashboard, with a ten-file context portfolio, a correction log, and about twenty skill specs.
