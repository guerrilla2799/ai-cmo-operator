# AI CMO Operator
<img width="2752" height="1536" alt="ai-cmo-operator-banner" src="https://github.com/user-attachments/assets/7d23ccff-73fe-4dc2-b145-0ede892e4e5a" />


An open-source AI VP of Marketing for in-house B2B marketing teams. Built around three principles. The app and the agent are one system. Context loads modularly through a 10-file portfolio. Every skill ends with an action, not advice.

This is the operating system, not the application. You wire it into your stack (Claude + Postgres + Notion + your CRM). It runs your marketing function with an AI agent doing autonomous work while you supervise.

Cost to run: about $60 to $80/month in API spend.

---

## What this is

Two layers that compound over time.

**Autonomous layer (24/7).** Dashboard, daily ideas email, Slack summary, founder content drafts, meeting transcript sync, competitive digest, PMF assessment. No human in the loop.

**Operator layer (editor sessions).** Deep one-off analyses, hand-tuned outbound, ad-hoc scripts. Every correction you give the agent gets encoded into permanent code (a script, a prompt, a schema field, or the corrections log). Editor only.

The autonomous layer is what your team sees. The operator layer is the moat. The system gets sharper week over week because corrections compound.

---

## What's in this repo

```
ai-cmo-operator/
├── README.md                    ← you are here
├── BUILD_PROMPT.md              ← paste this into Claude Code or Replit Agent
├── OPERATOR.md                  ← agent identity template
├── CORRECTIONS-template.md      ← empty correction log
├── ARCHITECTURE.md              ← system design + data flow
├── MCP_CONFIG.md                ← MCP wiring patterns
├── VALIDATION_CHECKLIST.md      ← validate before building
├── EVALUATION_TESTS.md          ← three tests with pass criteria
├── WEEK_1_SCOPE.md              ← the tightened daily build plan
├── company-context/             ← 10-file context portfolio (templates)
├── wiring/                      ← three ways to attach context to AI tools
├── skills/                      ← skill specs (parent orchestrator pattern)
└── operator/                    ← AI CMO operational concerns
```

---

## How to use this

### If you have 10 minutes

Read this README and skim `company-context/identity.md` to see the template shape. Decide if the pattern fits your situation.

### If you have 30 minutes

Read [VALIDATION_CHECKLIST.md](VALIDATION_CHECKLIST.md) and run the four pre-build assumption checks for your stack and team. If they pass, you're ready to build.

### If you have an afternoon

Fill in the 10 context portfolio templates for your company. Validate the four assumptions. Read [WEEK_1_SCOPE.md](WEEK_1_SCOPE.md) for the tight Week 1 build plan. Decide if you have the bandwidth for a 4-week build.

### If you're committed to building

Paste [BUILD_PROMPT.md](BUILD_PROMPT.md) into Claude Code or Replit Agent. The prompt is self-contained. It embeds the stack, the architecture, the staged build order, and points to every other file in this repo.

---

## The principles

### 1. Modular context, not monolithic

10 markdown files in `company-context/`. Each represents a different dimension. Identity. Role and responsibilities. Current projects. Team. Tools. Communication style. Goals. Preferences. Domain knowledge. Decision log.

Each cron and skill loads only the 2 to 5 files it actually needs. Loading all 10 for every task dilutes the prompt.

Pattern source: Nathan Whittemore's [Personal Context Portfolio](https://github.com/nlwhittemore/personal-context-portfolio).

### 2. App and agent are one system

Production dashboard for the team plus cockpit agent for the operator. Same Postgres. Same secrets. Same codebase. Features graduate from chat to button when they prove repeatable.

Pattern source: [SaaStr's 10K](https://www.saastr.com/) (Amelia Lerutte + Jason Lemkin).

### 3. Operator-mode default

Every skill ends with an action. File written. Draft created. Notion task updated. Email queued. Decision routed. Never just advice.

Pattern source: [Sabrina Ramonov](https://www.sabrina.dev/). "Claude Code doesn't chat. It acts."

### 4. Parent orchestrator + specialist sub-agents

The orchestrator's only job is to route. Specialists do the work. Each specialist has a tight scope and a clear `ends-with` contract.

Pattern source: [Nate Herk](https://www.nateherk.com/).

### 5. Two-layer memory

Immutable playbook (`OPERATOR.md` plus `company-context/`). Mutable corrections (`CORRECTIONS.md`, append-only). Every redirect you give the agent goes in the log. Next morning's prompt loads the new correction. Sharper week over week.

Pattern source: Sabrina Ramonov + [Tiago Forte's pivot from PKM to Personal Context Management](https://fortelabs.com/blog/introducing-the-ai-second-brain/).

### 6. Defensive layers

Hallucination guard catches invented numbers. Messaging rules check enforces your voice guide as deterministic code. Disclosure gate catches compliance-sensitive language. Cost ceiling auto-pauses if a cron loops. Kill switch stops everything in 30 seconds when something goes wrong.

### 7. Stage discipline

Don't recommend Series B tactics at PMF Level 1 to 2. The system enforces this in code. If a skill suggests broad paid social or an SDR team at seed stage, the stage-discipline check auto-rejects.

Pattern source: First Round Capital's [PMF Levels framework](https://review.firstround.com/).

---

## The 4-week build order

Read [WEEK_1_SCOPE.md](WEEK_1_SCOPE.md) for the tight Week 1 plan. Broad arc below.

**Week 0 (4 to 5 hours, blocking).** Validate four foundational assumptions per [VALIDATION_CHECKLIST.md](VALIDATION_CHECKLIST.md). Pre-write the three evaluation tests in [EVALUATION_TESTS.md](EVALUATION_TESTS.md).

**Week 1.** Foundation + daily ideas email + corrections feedback loop. Tight scope. Three things end to end. Plus the operational defenses (backup, kill switch, cost control) wired before any cron fires.

**Week 2.** Meeting sync (Granola or Fathom or your transcript source). Slack summary. 30-day labeling phase begins. Number accuracy backtest.

**Week 3.** Founder content drafts. Outbound tracking. Competitive digest. PMM motion skills (positioning, battlecards, customer proof, enablement, launch).

**Week 4.** PMF assessment. 4 Ps diagnosis. Dashboard. Voice unblind test. Founder decision velocity baseline.

---

## The stack

| Layer | Choice |
|---|---|
| Hosted runtime + DB | Netlify (frontend + scheduled functions) + Supabase (Postgres, auth) |
| Backend | Node.js + TypeScript (Supabase Edge Functions / Netlify Functions) |
| Frontend | React + TypeScript + Vite + Wouter + TanStack Query + Tailwind + shadcn/ui + Recharts |
| DB | Postgres (Supabase) + Drizzle ORM |
| Background jobs | [Claude Agent SDK](https://docs.claude.com/en/api/agent-sdk) (NOT headless `claude -p`, cannot load MCPs) |
| LLM | [Claude](https://www.anthropic.com/) tiered (Haiku for routing, Sonnet for analysis, Opus for founder content + exec memos) |
| Email | Resend |
| Slack | Webhook |
| Notion writes | Notion MCP from editor, direct API from cron |
| Meeting transcripts | Granola MCP primary, alternatives noted in [MCP_CONFIG.md](MCP_CONFIG.md) |
| Google Workspace | Google Workspace MCP for Gmail + Drive + Calendar |
| CRM | Your CRM (HubSpot, Salesforce, Pipedrive, Attio, etc.) — schema is source-agnostic |
| Enrichment + outbound | [Clay](https://www.clay.com/) recommended (locks in regardless of CRM choice) |

---

## What this is not

- Not a SaaS product. You run it yourself.
- Not a generic "AI marketing agent." It's an opinionated operating system you customize for your company.
- Not a chatbot. Every interaction ends with an action.
- Not a replacement for marketing strategy. It's the execution layer.
- Not a "set it and forget it" system. Expect 3 hours per week managing it (per SaaStr's lesson that humans become the bottleneck).

---

## Costs

Estimated monthly Anthropic API spend: $60 to $80.

Infrastructure: Supabase free tier works for v1 (under 500MB). Netlify free tier works. Resend free tier covers up to 3,000 emails/month.

Total operating cost: under $100/month at v1 scale.

For comparison, [SaaStr's full 10K + QBee stack](https://www.saastr.com/254-thats-what-it-cost-us-to-run-our-two-ai-vps-last-month/) runs about $254/month for two AI VPs combined.

---

## License

MIT. Fork it, customize it, use it however you want.

---

## Credits

The architecture and patterns in this repo were stolen, adapted, and recombined from a lot of public work. The biggest debts:

- **Nathan Whittemore** for the [Personal Context Portfolio](https://github.com/nlwhittemore/personal-context-portfolio). The 10-file modular structure is the core of how this repo works.
- **SaaStr (Amelia Lerutte + Jason Lemkin)** for the [10K AI VP Marketing](https://www.saastr.com/) experiments. The "app and agent are one system" architectural principle, the 30-day labeling phase, and the "bad context equals bad output" discipline all come from their public writing.
- **Sabrina Ramonov** for the Claude Code as OS thinking. Two-layer memory, skills over prompts, operator-mode default.
- **Nate Herk** for the parent orchestrator + specialist sub-agents architecture.
- **Chase Hannegan** for the build order (memory → consistency → access → agents).
- **Kieran Flanagan** for the AI Innovation Pod concept and "data layer as moat."
- **Kyle Norton** for "Don't Buy Your GTM Brain" and the 6-layer GTM AI stack.
- **Tiago Forte** for the pivot from Personal Knowledge Management to Personal Context Management.
- **First Round Capital** for the PMF Levels framework that drives stage discipline.

If you build something from this, send a pull request with a link in this section. I want to know what people build.

---

## Questions, issues, forks

Open an issue. Send a pull request. Or just fork it and run with it. The compounding only happens if more people are building.

If you want to talk through your specific situation before building, find me on LinkedIn or via my newsletter at stackandscale.ai.

---

*Last updated 2026-06-06.*
