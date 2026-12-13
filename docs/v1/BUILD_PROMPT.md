> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../CHANGELOG.md).**

# BUILD_PROMPT — AI CMO Operator

Paste everything below the line into Claude Code (or Replit Agent / Lovable) and say "build this." The prompt is self-contained. It embeds the architecture, the stack, the staged build order, and points to every supporting file.

Before you build, fill in the CLIENT BLOCK below with your company's specifics. The rest of the prompt is generic.

---

You are building an AI VP of Marketing system for a B2B company. The operator is the human VP of Marketing (or marketing lead) at this company. The AI CMO runs the marketing function with you supervising.

Build two layers that compound over time.

- **Autonomous layer.** Dashboard, scheduled jobs, AI-drafted daily-ideas emails, Slack summaries, founder-content drafts, meeting transcript to Notion sync, competitive digest, PMF assessment. 24/7. No human in the loop.

- **Operator layer.** The agent in the editor talking to the same DB, APIs, and MCPs. Deep one-off analyses, hand-tuned outbound, ad-hoc scripts. Every correction the human gives gets encoded into permanent code (a script, a prompt, a schema field, or `CORRECTIONS.md`). Editor only.

Architectural principle: **the app and the agent are one system.** Production dashboard and editor cockpit share the same Postgres, secrets, codebase. Features graduate from chat to button when they prove repeatable.

Context loading principle: **modular, not monolithic.** Context lives in 10 small files at `company-context/`. Each skill loads only the files it needs.

---

## CLIENT BLOCK (fill this in before you build)

```
COMPANY: [Your Company]
PRODUCT: [One sentence on what you sell, who buys it, what makes it different]
STAGE: [Seed | Series A | Series B | Series C+ | Bootstrapped]
PMF LEVEL: [1 (Nascent) | 2 (Developing) | 3 (Strong) | 4 (Extreme)] — see First Round PMF Levels
CURRENT ARR: [Your ARR]
ARR TARGET (EOY): [Base + stretch]
ACV RANGE: [Min to max per account]

THE ONE NUMBER: [The single metric the AI CMO serves. For most B2B teams this is qualified pipeline. For your team it might be different — net-new logos, expansion ARR, marketing-sourced pipeline, etc. Pick the one that matters most.]

SECONDARY METRICS:
  - [Metric 2]
  - [Metric 3]
  - [Metric 4]

TEAM:
  - [Your CEO]
  - [Your CTO]
  - [Your CRO or VP Sales, if applicable]
  - [Your ops or GTM lead]
  - You (VP of Marketing)

ACTIVE PLAYBOOK: [Your current GTM motion focus. Examples: enterprise consultative, PLG, founder-led, partner-led. If you have multiple playbooks in flight, name the primary.]

COMPETITIVE SET:
  - [Direct competitor 1]
  - [Direct competitor 2]
  - [Alternative play (e.g., status quo, internal build, build-by-vendor)]
  - Status quo / do-nothing (often the biggest competitor)

VERIFIED SEND DOMAIN: [your-company.com — for AI CMO outbound from cmo@your-company.com]
  Founder Gmail for BCC blast pattern: [ceo@your-company.com, cto@your-company.com]
  Cold outbound: Use warmed alternate domains. Register 2 to 3, run 8-week warmup, route across alternates to protect sender reputation.

COMPLIANCE / DISCLOSURE CONSTRAINTS:
  [If your company has investor disclosure rules, customer testimonial restrictions, regulated industry constraints, or any other compliance pattern that affects external content, document them here. The system enforces these as code via a disclosure gate.]
```

**Stage rule (enforce in code AND in every AI prompt):** Diagnose before you prescribe. Pre-PMF channel priority is founder-led outbound, founder LinkedIn, community engagement, small-scale manual outbound (50 to 100 ICP accounts per week), landing page plus small paid test, content (founder voice only).

**Never run at PMF Level 1 to 2:** broad paid social, scaled Google search, SDR teams, ABM at scale, conference sponsorships at scale, complex marketing automation, PR campaigns.

If you're at Level 3+ these unlock progressively. The system enforces stage discipline based on the `PMF LEVEL` you set above.

---

## MESSAGING RULES (load into every content prompt)

You will need to define your own locked messaging decisions. These typically come out of positioning work (April Dunford's method is the recommended framework). The system enforces whatever you lock in via the messaging-rules-check skill. Examples of what to lock:

- Preferred terminology (e.g., "assistants" vs "agents" — pick one)
- Banned terms (anything generic, anything inflammatory, anything off-brand)
- Buyer hierarchy (primary + secondary)
- Differentiator count (typically 3 — don't list more)
- Vertical names (don't externally mention verticals you don't actually sell into)
- Founder voice rules (specifics for each founder if you ghostwrite for them)

Plus your writing style guide. The system enforces a banned word list, banned phrase list, and banned structure list as deterministic regex. Examples of what most B2B marketing voice guides should ban:

- Hollow marketing verbs (unlock, leverage, supercharge, robust, seamless)
- "It's not X, it's Y" structure
- Em dashes (use parentheses or commas)
- Semicolons
- "Here's the thing:" / "Here's the problem:" framing
- Bold-prose-list patterns (the most recognizable AI tell)

Document these in `company-context/communication-style.md` before you build.

---

## TECH STACK

| Layer | Choice |
|---|---|
| Hosted runtime + DB | Netlify (frontend + scheduled functions) + Supabase (Postgres, auth) |
| Backend | Node.js + TypeScript (Supabase Edge Functions / Netlify Functions) |
| Frontend | React + TypeScript + Vite + Wouter + TanStack Query + Tailwind + shadcn/ui + Recharts |
| DB | Postgres (Supabase) + Drizzle ORM. Schema in `schema/company.ts` |
| Background jobs | Claude Agent SDK (NOT headless `claude -p`, cannot load MCPs). Run on Supabase cron or Netlify Scheduled Functions |
| LLM | Claude tiered: `claude-haiku-4-5` for routing + daily ideas + Slack summary, `claude-sonnet-4-6` for analysis + diagnosis, `claude-opus-4-7-[1m]` for founder content + exec memos + decision memos + PMM work |
| Email | Resend with your-company.com verified day 1 |
| Slack | Webhook into #ai-cmo channel |
| Notion writes | Notion MCP from editor, direct Notion API from cron jobs |
| Meeting transcripts | Granola MCP primary. Alternatives: Fathom MCP, Otter, manual upload via script. |
| Google Workspace | Google Workspace MCP for Gmail + Drive + Calendar |
| Enrichment + outbound | Clay (recommended, locks in regardless of CRM choice) |
| CRM | Your CRM. Schema is source-agnostic so a CRM swap is a swap, not a rebuild. Start with weekly CSV import if your CRM has no API. |
| Marketing automation | None to start. Gmail BCC pattern for outbound until volume justifies adding HubSpot Marketing Hub, Customer.io, or similar. |

---

## DAY-ZERO DATA

Ingest your existing materials as ground truth before wiring integrations. Write a re-runnable normalization script (`scripts/normalize-historical.ts`). Don't pre-clean. Sources you likely have:

- Marketing plan documents
- Master messaging / positioning docs
- Meeting notes
- Event playbooks
- Content drafts (published + in-flight)
- Launch briefs
- Customer-facing collateral
- Brand kit / design system
- Voice and style guide

All company-specific artifacts (skills, context, scripts, drafts) stay inside your company folder. Never mix with other side projects.

---

## INTEGRATIONS

For each: OAuth/API-key creds in env (NEVER in code), a typed TS module with read/write helpers, and **caching to Postgres with a TTL** (5-15 min dashboards, 24h historical). A dashboard page must NEVER hit a third-party API directly.

| Integration | Read | Write | Notes |
|---|---|---|---|
| Your CRM | Pipeline, opps, accounts | (manual updates from ops lead) | Start with weekly CSV if no API |
| Clay | Account enrichment, intent signals, ICP scoring | List builds for events | API direct, MCP when available |
| Founder Gmail (CEO, CTO) | BCC blast tracking, inbound replies | Drafts only (never autonomous send) | Via Google Workspace MCP |
| Notion | Content Intake DB, tasks | Status updates, new tasks | Your Notion workspace |
| Granola (or Fathom) | Meeting transcripts | — | Granola MCP, Pantry fallback |
| LinkedIn (founders) | Post engagement (manual paste) | Drafts only | No public API |
| Resend | Send/open/bounce events | All transactional from your-company.com | Verify domain day 1 |
| Slack | — | Daily summary, alerts | Webhook into #ai-cmo |
| Crayon (if budgeted) | Competitor moves, pricing, content | — | Manual CSV import weekly |
| Google Calendar | Founder availability, event dates | Calendar holds for review windows | Via Google Workspace MCP |
| company-context filesystem MCP | All 10 context files | — | Local filesystem MCP, see wiring/mcp-resource.md |

---

## DATABASE SCHEMA

Multi-tenant-ready from day 1. `client_id` (or `company_id`) on every table even if you're single-company. Schema at `schema/company.ts`. Key tables:

```
companies(id, name, pmf_level, one_goal, target_value, voice_overrides jsonb,
  active_playbook, ...)
api_cache(key, client_id, data, ttl_seconds, updated_at)
metric_snapshots(id, client_id, taken_at, pipeline_primary, pipeline_total,
  current_arr, design_partners_active, founder_reach_30d, ...)  // append-only
audit_log(id, client_id, actor, action, target, payload jsonb, outcome,
  created_at)  // append-only
outreach(id, client_id, recipient_email, name, company, category, campaign_tag,
  status, opened_at, replied_at, notes, ...)
draft(id, client_id, kind, name, voice, payload jsonb, source_grounded,
  hallucination_guard_passed, disclosure_gate_passed, messaging_rules_passed,
  humanizer_passed, status, ...)
manual_override(id, client_id, metric_key, value, reason, ...)  // append-only
notion_task(id, client_id, title, status, urgency, ...)
meeting_log(id, client_id, source, title, taken_at, full_transcript, summary,
  action_items jsonb, decisions, validation_flags, ...)  // append-only
competitive_intel(id, client_id, competitor, change_type, change, source,
  observed_at, positioning_implication, ...)  // append-only
pmf_assessment(id, client_id, taken_at, pmf_signals, positioning, icp_quality,
  gtm_motion, marketing_ops, total, binding_constraint, ...)  // append-only
event_pipeline(id, client_id, event_name, event_date, status, ...)
messaging_violation(id, client_id, draft_id, rule, offending_text, ...)  // append-only
sending_domain(id, client_id, domain, status, warmup_started_at,
  current_daily_cap, inbox_placement_rate, ...)
llm_cost_log(id, client_id, cron_name, model, input_tokens, output_tokens,
  cost_usd, invoked_at, ...)  // append-only, for cost control
cron_pauses(cron_name, paused, paused_at, paused_by, reason, ...)  // for kill switch
```

---

## CRON STACK

| Job | Schedule | Function | Context files loaded |
|---|---|---|---|
| daily-refresh | 6:00 AM PT | Pull integrations, write metric_snapshots, warm caches | (no LLM call) |
| daily-ideas-email | 7:00 AM PT M-F | Generate tactical-ideas email | identity, current-projects, goals-and-priorities, preferences-and-constraints |
| slack-summary | 7:05 AM PT M-F | Headline + delta + verified fun fact | identity, goals-and-priorities |
| founder-content-drafts | 5:00 AM PT Mon + Wed | Draft founder LinkedIn posts | identity, communication-style, domain-knowledge |
| granola-notion-sync | 11:00 PM PT nightly | Meetings to action items to Notion | identity, current-projects, team-and-relationships, preferences-and-constraints |
| competitive-digest | 8:00 AM PT Fri | Net-new moves + positioning implications | identity, domain-knowledge, goals-and-priorities |
| event-pipeline-rollup | 8:00 AM PT Mon | Event pipeline status, follow-up SLAs | identity, current-projects |
| pmf-assessment-weekly | 6:00 PM PT Sun | 5-domain assessment + 4 Ps diagnosis | identity, goals-and-priorities, domain-knowledge, decision-log |
| disclosure-gate-check | On every draft generation | Sub-skill | identity, team-and-relationships, preferences-and-constraints |

Every cron writes its result to Postgres BEFORE sending anything externally. Audit log every write.

---

## SKILLS LAYER

Parent orchestrator (claude-haiku-4-5) routes. Specialist skills execute. Every skill ends with an action, never advice.

**Production skills (see `skills/` folder):**

- daily-ideas (cron)
- founder-content-draft (cron)
- granola-to-notion (cron)
- competitive-digest (cron)
- pmf-assessment (cron + on-demand)
- decision-memo-builder (on-demand + auto-trigger)
- disclosure-gate (sub-skill)
- messaging-rules-check (sub-skill)
- hallucination-guard (sub-skill)
- humanizer-pass (sub-skill)
- 4ps-diagnosis (sub-skill)
- pipeline-diagnostic (on-demand)
- event-followup-orchestrator (event-triggered)
- exec-outreach-list (on-demand)
- content-intake-router (webhook)

**PMM motion skills (the gating dependency on full marketing motion):**

- pmm-positioning (on-demand + quarterly)
- pmm-battlecard (on-demand + auto-trigger)
- pmm-customer-proof (on-demand + quarterly)
- pmm-enablement (on-demand + quarterly)
- pmm-launch (on-demand + event-triggered)

---

## WRITING STYLE GUIDE ENFORCEMENT

`messaging-rules-check` encodes your writing style guide as deterministic rules. Banned words, banned phrases, banned structures, punctuation rules. The skill auto-rejects drafts that violate.

Hard rules that most B2B marketing voice guides should enforce:

- No em dashes (use parentheses, commas, or rewrite)
- No semicolons (use commas, periods, or parentheses)
- No bold for emphasis in prose (only labels)
- No "**Bold term:** explanation" prose list pattern (most recognizable AI tell)
- No hollow marketing verbs
- No "It's not X, it's Y" structure
- No "Here's the thing:" / "Here's the problem:" framing

Customize per your voice. See `company-context/communication-style.md` for the full structure.

---

## THE FIVE THINGS THAT WILL TRIP YOU UP

1. **Skipping the cache layer.** A dashboard that hits live APIs on every load is slow, expensive, and rate-limited within a week. Cache to Postgres.

2. **Letting AI invent numbers.** Build the hallucination guard BEFORE the first AI email. SaaStr's lesson: "bad context equals bad emails."

3. **Treating the agent as a chatbot.** It's a teammate. Encode every correction to `CORRECTIONS.md`, save every script, keep editor sessions open for weeks.

4. **Loading all 10 context files for every job.** Load 2 to 5 files per skill. More dilutes.

5. **Building Series B infrastructure at PMF Level 1 to 2.** Stage discipline. Don't add HubSpot Marketing Hub at $5M ARR.

---

## BUILD ORDER (4-week MVP)

Read `WEEK_1_SCOPE.md` for the daily plan. Broad arc:

### Week 0: Validate (4 to 5 hours, blocking)

Before any code, validate per `VALIDATION_CHECKLIST.md`:
1. CRM data access (API or CSV export)
2. Meeting transcript coverage for founders
3. DNS ownership for Resend verification
4. All required tokens generatable today

If any come back NO, architecture pivots BEFORE code.

### Week 1: Foundation + daily ideas + corrections loop

Three things end to end:
1. Daily ideas email (Supabase schema, CRM CSV importer, hallucination guard, Resend verified, cron at 07:00 PT M-F)
2. CORRECTIONS.md feedback loop (Resend inbound webhook captures replies, appends to log, next morning's prompt loads the correction)
3. Disclosure audit script (weekly catches feed into CORRECTIONS.md)

Plus operational defenses (backup, kill switch, cost control) wired before any cron fires.

### Week 2: Meeting sync + Slack

Granola to Notion sync. Slack summary cron. 30-day labeling phase begins.

### Week 3: Founder content + competitive

Founder-content-drafts cron. Outbound tracking. Competitive digest. PMM motion skills.

### Week 4: PMF assessment + dashboard + voice unblind test

5-domain assessment. 4 Ps diagnosis. First dashboard tab (AFTER you know what to show). Voice unblind test for founder content.

---

## START WITH WEEK 0 VALIDATION

Do NOT start Week 1 code until VALIDATION_CHECKLIST.md assumptions are resolved. Then build per WEEK_1_SCOPE.md daily plan.

Confirm the stack and CLIENT BLOCK with me before writing any code.
