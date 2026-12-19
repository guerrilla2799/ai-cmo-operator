# AI CMO Operator
<img width="2752" height="1536" alt="ai-cmo-operator-banner" src="https://github.com/user-attachments/assets/7d23ccff-73fe-4dc2-b145-0ede892e4e5a" />

An AI CMO that runs inside Claude Code, in a folder you clone, for in-house B2B marketing leads. It keeps your company's context in eleven markdown files, writes you a daily brief, logs every correction you give it, and checks numbers, quotes, and voice before anything leaves the building. It drafts, and you send.

With no server, database, or dashboard to run, you open a session in the folder, say "resume", and it picks up where the last session left off.

## v2, December 2026

v1 (June 2026) described seven scheduled jobs, a Postgres database, a React dashboard, and a 7am email, for $60 to $80 a month. I ran versions of it with three companies for six months, and the scheduled stack never ran. The first install logged no new corrections in its first month, and the second company never built the stack. The modes barely ran either, writing two output files across all three companies through December 12. The end-of-session wrap stuck, though, and when I counted on December 13 the three companies' correction logs held 429 entries.

So v2 is rebuilt around the context files and the wrap and promote loops, with one daily brief on top. Four of the other modes come back as opt-in extras, and the scheduled stack is gone. [docs/field-notes.md](docs/field-notes.md) has the full account and [CHANGELOG.md](CHANGELOG.md) lists every change.

## Quick start

```bash
git clone https://github.com/guerrilla2799/ai-cmo-operator.git
cd ai-cmo-operator
claude
```

Then say "set up my AI CMO". [INSTALL.md](INSTALL.md) covers permissions, keeping your workspace private, and Codex.

## How it works

| Loop | Say | What happens |
|---|---|---|
| Run | "resume" or "daily brief" | Restates where things stand, then writes a brief to `workspace/outputs/`. The brief names the one constraint that matters most (Persona, Problem, Promise, or Product), three to five actions tied to your One Number (the single metric you're trying to grow), what's waiting on someone, and what to say no to. |
| Wrap | "wrap up" | Writes a status block to `STATE.md` and logs each correction from the session with an ID. If there were none, it says so and records that too. |
| Promote | Monthly, or whenever `cmo-health` raises PROMOTE_DUE | Writes the unpromoted corrections into the context files as standing rules, so later runs load a short list of rules instead of a long log. |

Everything about your company lives in `workspace/`, which git ignores as a whole. Templates are tracked and your filled-in copies aren't, so a normal commit and push of your fork leaves them out ([docs/data-boundary.md](docs/data-boundary.md) covers the exceptions).

## The skills

| Skill | Job |
|---|---|
| `ai-cmo` | Setup, resume, and routing. Start here. |
| `cmo-brief` | The daily brief |
| `cmo-wrap` | End-of-session state and corrections |
| `cmo-promote` | Promotion of corrections into the context files, monthly or whenever `cmo-health` raises PROMOTE_DUE |
| `cmo-claims` | Checks the figures, quotes, and registered names in a draft against the claims register |
| `cmo-voice` | Banned terms by script, voice by an independent reviewer |
| `cmo-health` | Corrections per week, unpromoted count, stale files, drafts not sent |

Four extras sit in `extras/`, and each stays off until you copy its folder into `skills/`. They cover decision memos, founder content, a competitive scan, and a stage check. Turn one on after the brief has been in daily use for two weeks ([docs/extending.md](docs/extending.md)).

## The checks, and their limits

`extract_claims.py` compares the figures, quotes, and registered names it finds in a draft with `ground-truth/claims-register.md`, `banned_terms.py` checks the draft against your banned-terms list, and `health.py` counts corrections, stale files, and unsent drafts. Each exits 1 when it finds something. If `extract_claims.py` or `banned_terms.py` can't run, the draft is NOT CLEARED, even if the model checked it by hand.

The final read of any external draft goes to `cmo-judge`, a read-only subagent that never sees the session the draft was written in.

`.claude/settings.json` puts common send tools behind an `ask` prompt, and setup checks your connected tools for any write tool without a rule. Those rules work by tool name, though, so a shell command or a connector nobody listed can still send. [docs/architecture.md](docs/architecture.md) lists what each check can't catch.

## Requirements

Claude Code (tested on 2.1.260), Python 3.9 or later, and git. The scripts use the standard library only.

In a fresh clone, Codex found all seven skills through `.agents/skills` and ran `cmo-health`. It doesn't read the `ask` rules and has no judge subagent, so in Codex your approval mode is the send gate, and reviews are labeled `review: same-context`.

## Coming from Issue 42?

| v1 file | In v2 |
|---|---|
| `BUILD_PROMPT.md` | Now a stub. Open the folder in Claude Code and say "set up my AI CMO". The full v1 prompt is in `docs/v1/`. |
| `OPERATOR.md` | Rewritten. Rules, the three loops, and the load map. |
| `company-context/` (10 files) | `templates/company-context/` (11 files, adds `working-rules.md`). Setup copies them into `workspace/`. |
| `CORRECTIONS-template.md` | `templates/memory/CORRECTIONS.md`, with IDs, plus `CORRECTIONS-INDEX.md` and `STATE.md` |
| `skills/*.md` (specs) | Seven core skills in `skills/<name>/SKILL.md`, four extras. Old specs in `docs/v1/skills/`. |
| `EVALUATION_TESTS.md` | Kept and updated. The corrections-per-week health metric comes first now. |
| `ARCHITECTURE.md`, `MCP_CONFIG.md`, `WEEK_1_SCOPE.md`, `VALIDATION_CHECKLIST.md`, `operator/`, `wiring/` | `docs/v1/`, marked as a design record. `docs/architecture.md` and `docs/wiring.md` replace ARCHITECTURE and `wiring/`. The rest have no v2 version. |

## What to expect

Each run happens in your session when you ask, unless you schedule the brief, and ends with a file written under `workspace/`. It works from the strategy you write into its files, so it can't stand in for one. Plan on a few minutes a day reading the brief and correcting it.

## License

MIT. Fork it, change it, and use it any way you want.

## Credits

v1's design borrowed from a lot of public work, and most of what it borrowed is still in v2. Nathaniel Whittemore's [Personal Context Portfolio](https://github.com/nlwhittemore/personal-context-portfolio) is the biggest debt, because the modular context files come straight from it. SaaStr's [10K AI VP Marketing](https://www.saastr.com/) experiments, run by Amelia Lerutte and Jason Lemkin, gave me the 30-day labeling phase and the rule that bad context means bad output. I took the two-layer memory and the operator-mode default from Sabrina Ramonov's writing on Claude Code as an operating system.

Thanks also to Nate Herk for the orchestrator and specialist pattern, Chase Hannegan for the build order (memory, then consistency, then access, then agents), Kieran Flanagan for the AI Innovation Pod and the idea of the data layer as a moat, Kyle Norton for "Don't Buy Your GTM Brain" and his six-layer GTM AI stack, Tiago Forte for the turn from personal knowledge management to personal context management, and First Round Capital for the PMF Levels framework.

If you build something from this, send a pull request with a link in this section.

## Questions

Open an issue or send a pull request. If you want to talk through your situation first, find me on LinkedIn or at [stackandscale.ai](https://stackandscale.ai).
