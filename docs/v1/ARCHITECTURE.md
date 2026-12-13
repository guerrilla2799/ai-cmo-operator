> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../CHANGELOG.md).**

# ARCHITECTURE.md — AI CMO Operator

System design built around three principles. The app and the agent are one system (SaaStr 10K). Context loads modularly, not monolithically (Nathan Whittemore's PCP). Operator mode default — every skill ends with an action (Sabrina Ramonov).

---

## 1. The Three-Layer Mental Model

```
┌───────────────────────────────────────────────────────────────┐
│                   AUTONOMOUS LAYER (24/7)                     │
│                                                               │
│  Dashboard ↔ Postgres ↔ Cron Jobs ↔ Claude (Haiku/Sonnet/Opus)│
│      ↓             ↓           ↓                              │
│  Team sees     Audit log   Drafts queued for review           │
│  live numbers  every write Slack/email summaries              │
└───────────────────────────────────────────────────────────────┘
                            ↑
                            │  same DB, same APIs, same context portfolio
                            ↓
┌───────────────────────────────────────────────────────────────┐
│                  OPERATOR LAYER (editor)                      │
│                                                               │
│  Human ↔ Claude Code ↔ /scripts ↔ Postgres / APIs / MCPs      │
│                ↓              ↓                                │
│           corrections    re-runnable analyses                  │
│           ↓                                                    │
│    encoded into CORRECTIONS.md + company-context/ + scripts/  │
└───────────────────────────────────────────────────────────────┘
                            ↑
                            │  loads selectively, per use case
                            ↓
┌───────────────────────────────────────────────────────────────┐
│           CONTEXT PORTFOLIO LAYER (company-context/)          │
│                                                               │
│  10 markdown files. Filesystem MCP exposes them. Every        │
│  cron and editor session loads only the files it needs.       │
│                                                               │
│  identity, role-and-responsibilities, current-projects,       │
│  team-and-relationships, tools-and-systems,                   │
│  communication-style, goals-and-priorities,                   │
│  preferences-and-constraints, domain-knowledge, decision-log  │
└───────────────────────────────────────────────────────────────┘
```

The autonomous layer is what the team sees. The operator layer is the moat. The context portfolio is the shared source of truth across both.

---

## 2. Data Flow (one production day)

```
06:00 — daily-refresh cron
  ├─ Pull CRM (CSV import or API)
  ├─ Pull Clay (account enrichment, intent signals)
  ├─ Pull founder Gmail (BCC blast tracking)
  ├─ Pull Notion (Content Intake DB, tasks)
  ├─ Pull Granola (new meetings since last run)
  ├─ Pull LinkedIn (manual paste pattern)
  ├─ Compute metric_snapshots row (append-only)
  └─ Warm caches (5min, 15min, 24h tiers)

07:00 — daily-ideas-email cron
  ├─ Load 4 company-context files via filesystem MCP
  ├─ Load today's metric_snapshots + delta from yesterday
  ├─ Load CORRECTIONS.md filtered for relevance
  ├─ Claude Haiku generates 3 to 5 tactical ideas
  ├─ Hallucination guard validates numbers
  ├─ Messaging rules check validates terminology
  ├─ Resend → VP of Marketing
  └─ Mirror to draft table

07:05 — slack-summary cron
  ├─ Load identity + goals-and-priorities
  ├─ Headline + delta + verified fun fact
  └─ Slack webhook to #ai-cmo

Mon + Wed 05:00 — founder-content-drafts cron
  ├─ Load identity, communication-style, domain-knowledge
  ├─ Load source corpus
  ├─ CEO + CTO drafts in their respective voices
  ├─ Run disclosure gate, messaging rules, hallucination guard, humanizer
  ├─ Save to draft table
  └─ Slack ping for Thursday review

23:00 — granola-notion-sync cron
  ├─ Load identity, current-projects, team-and-relationships, preferences
  ├─ Pull meetings since last sync
  ├─ Run transcript cleanup
  ├─ Extract action items with Opus
  ├─ Dedup against existing Notion tasks
  ├─ Create net-new tasks
  └─ Slack post-summary

Fri 08:00 — competitive-digest cron
  ├─ Load identity, domain-knowledge, goals-and-priorities
  ├─ Pull Crayon + web monitoring
  ├─ Surface 3 net-new moves
  └─ Email + Slack pin

Sun 18:00 — pmf-assessment-weekly cron
  ├─ Load identity, goals-and-priorities, domain-knowledge, decision-log
  ├─ Pull last 90 days of metric_snapshots + meeting_log + etc.
  ├─ Auto-compute 5-domain scores
  ├─ Run 4 Ps diagnosis
  └─ Slack post if score shifted ≥2 points
```

---

## 3. Database Schema

`client_id` on every table (multi-tenant-ready). Key tables:

| Table | Purpose | Append-only? |
|---|---|---|
| companies | Company config, voice_overrides, targets | No |
| api_cache | Keyed cache for integration responses | No (TTL) |
| metric_snapshots | Daily roll-up | Yes |
| audit_log | Every write action | Yes |
| outreach | Hand-tuned outbound | No |
| draft | All AI-generated drafts | No |
| manual_override | Human overrides on computed metrics | Yes |
| notion_task | Mirror of Notion DBs | No |
| meeting_log | Meeting summaries + action items | Yes |
| competitive_intel | Competitor moves | Yes |
| pmf_assessment | 5-domain scores over time | Yes |
| event_pipeline | Events + pipeline tracking | No |
| messaging_violation | Locked-rule violations | Yes |
| sending_domain | Warmed alternates + health | No |
| llm_cost_log | Every Claude call cost | Yes |
| cron_pauses | Per-cron pause state | No |

---

## 4. Integration Pattern (Three Tiers)

### Tier 1: Real-time via Postgres cache (5 to 15 min TTL)

Dashboard reads. Never hit live API on a page load.

- Your CRM
- Clay
- Founder Gmail
- Notion Content Intake DB
- Resend events
- Slack events

### Tier 2: Nightly batch

Analytics + AI prompts. 24h TTL.

- Granola meetings (always-append)
- LinkedIn engagement (manual paste)
- Crayon competitive moves
- Google Calendar
- Historical CSV exports (weekly normalize)

### Tier 3: On-demand via MCP (editor)

- Notion MCP (write/update pages)
- Granola MCP (pull specific transcripts)
- Google Workspace MCP
- Pantry MCP (Granola fallback)
- Clay MCP (when available)
- Filesystem MCP exposing company-context/

---

## 5. Frontend Dashboard Spec

Three tabs. Headline strip above.

### Headline strip

Four numbers tied to The One Number. Stale-while-revalidate.

### Tab 1: Overview / PMF

- 5-Domain Assessment card (auto-scored)
- 4 Ps diagnosis (binding constraint)
- Pipeline funnel
- Trend lines
- Stage discipline check

### Tab 2: Active Campaign

- Current sprint
- Notion tasks mirror
- Event pipeline status
- Outreach table (Exec / Reactivation / Event invite / Post-event)
- Sending domain health

### Tab 3: Founder Content & Social

- Content calendar
- LinkedIn performance
- Draft queue
- Pillar balance
- Inbound from content

---

## 6. Founder Content Pipeline

```
   Pillar Selector (weighted by recent cadence)
              ↓
   Source-grounded outline (must cite source)
              ↓
   Voice-specific draft (CEO | CTO | Company)
              ↓
   Messaging rules check (full style guide)
              ↓
   Hallucination guard (numbers verified)
              ↓
   Disclosure gate (compliance language)
              ↓
   Humanizer pass (AI tells removed)
              ↓
   draft table (queued)
              ↓
   Slack ping → Thursday review window
              ↓
   Founder approves
              ↓
   Manual publish (NEVER autonomous)
```

Founder content NEVER auto-publishes. Hard rule.

---

## 7. Email Pipeline

| Type | From | Send mode |
|---|---|---|
| Daily ideas | cmo@your-company.com | Auto-send to VP (internal) |
| Slack summary | (webhook) | Auto-send (internal) |
| Outbound exec outreach | cmo@your-company.com OR founder Gmail | Review + click-to-send |
| Cold outbound | Warmed alternates (rotated) | Review + click-to-send |
| Post-event thank-you | Founder Gmail | Review + click-to-send via Gmail draft |
| Re-engagement | cmo@your-company.com | Review + click-to-send |

Resend bounce caveat: "bounced" includes suppression-list hits, not just SMTP failures.

---

## 8. Sending Domain Warmup

For cold outbound to scale beyond founder networks, register warmed alternate domains. Track in `sending_domain` table.

| Domain | Status | Volume cap | Inbox health |
|---|---|---|---|
| your-company.com | Live, verified | Unlimited (within Resend tier) | Monitor |
| alt-1.com | Warmup week 1 to 8 | Gradual ramp 50 → 500/day | Track |
| alt-2.com | Warmup week 1 to 8 | Gradual ramp 50 → 500/day | Track |
| alt-3.com | Warmup week 1 to 8 | Gradual ramp 50 → 500/day | Track |

Pattern: 50 emails day 1, 100 day 2, 150 day 3, ramping to 500/day by week 4, full production by week 8.

---

## 9. Build Order (4-week MVP)

| Week | Foundation work | Visible win |
|---|---|---|
| 1 | Supabase + Drizzle schema, Resend verified, company-context filesystem MCP wired, CRM CSV importer, day-zero data ingested, headline strip live | First real pipeline numbers in dashboard |
| 2 | Daily-ideas email with hallucination guard, Slack summary, Granola to Notion sync, disclosure gate enforced, 30-day labeling phase begins | First daily ideas email at 07:00, grounded in real numbers |
| 3 | Founder-content-drafts cron, outbound tracking, competitive digest, PMM skills wired, 2 to 3 ad-hoc scripts | Founders see drafted LinkedIn posts in Thursday review |
| 4 | Stale-while-revalidate, dark mode + brand colors, 5-domain assessment card, 4-P diagnosis, event pipeline rollup, cold outbound domain warmup tracking | Dashboard becomes the screen opened first each morning |

---

## 10. What We're Not Building

- Public chatbot
- Multi-client tenant routing in production (single-company v1)
- ABM-at-scale
- Replacement for founder Gmail (drafts only)
- LinkedIn publish automation (manual founder publish)
- Anything that would be a Series B tactic at PMF 1 to 2
- General-purpose AI marketing agent
