# Tools and Systems

Your company's stack. What's locked. What might evolve.

---

## What's Locked vs. What May Evolve

Document which pieces of your stack are stable vs. which might change in the next 6 to 12 months. The schema is source-agnostic so a tool swap is a swap, not a rebuild.

## Current Stack

### CRM

**Tool:** [Your CRM. Examples: HubSpot, Salesforce, Pipedrive, Attio, Affinity, custom.]
**Status:** [Who has access. Adoption maturity.]
**Limitation:** [API access, CSV export, rate limits.]
**AI CMO integration:** [Start with weekly CSV import if no API. Build API wiring when available.]
**Replacement possibility:** [Note if you might swap.]

### Marketing Automation

**Tool:** [Your marketing automation, if any. Examples: HubSpot Marketing Hub, Customer.io, Marketo, Iterable, Klaviyo, none.]
**Status:** [Active, not yet implemented, paused.]
**AI CMO posture:** [How the AI CMO integrates. If "none currently," note when it might be added.]

### Data Enrichment + Outbound Orchestration

**Tool:** Clay (recommended, locked piece of stack regardless of CRM choice).
**Status:** [Active.]
**AI CMO integration:** [Account enrichment, intent signal pulls, ICP scoring, list builds for events.]

### Email Sending

**Verified domain:** [your-company.com — for AI CMO outbound]
**Founder Gmail accounts:** [ceo@your-company.com, cto@your-company.com — BCC blast pattern]
**Cold outbound domains:** [2 to 3 warmed alternates to be registered. 8-week warmup. Inbox health monitored.]

### Comms

**Tools:** Slack, Notion, Google Drive, Gmail (or your equivalent).
**Slack channel for AI CMO:** #ai-cmo (or your equivalent)
**Notion workspace:** [Your Notion workspace name. Content Intake DB ID if applicable.]
**Google Drive:** [Where strategic docs live.]

### Website

**Tool:** [Webflow, WordPress, Next.js custom, Framer, etc.]
**Contractor:** [If applicable.]

### Billing / Finance

**Tools:** [Out of AI CMO scope but useful context.]

### Meeting Recording

**Tool:** [Granola (recommended), Fathom, Otter, Read.ai, etc.]
**AI CMO integration:** Nightly sync of new meetings to meeting_log, action items extracted to Notion.

### Design

**Tool:** [Figma, Sketch, etc.]
**Brand kit location:** [URL to your design system.]

### Sales Intelligence

**Tool:** [Crayon, Klue, Kompyte, manual tracking.]
**Status:** [Active vs. not.]

### Analytics

**Tool:** [Your analytics stack: GA4, Mixpanel, Amplitude, etc.]
**AI CMO posture:** Build a unified metric_snapshots table in Postgres pulling from all sources.

---

## AI CMO Internal Stack

### Database

**Tool:** Supabase (Postgres + auth)
**Schema:** Drizzle ORM, defined in `schema/company.ts`

### Runtime

**Hosted:** Netlify (frontend + scheduled functions)
**Background jobs:** Claude Agent SDK on Supabase cron or Netlify Scheduled Functions. NOT headless `claude -p`.

### LLM

**Provider:** Anthropic Claude
**Model tiering:**
- `claude-haiku-4-5` for routing and daily-ideas
- `claude-sonnet-4-6` for analysis and diagnosis
- `claude-opus-4-7-[1m]` for founder voice content, exec memos, board decks, decision memos

### MCPs (active for AI CMO crons)

- `mcp__claude_ai_Granola__*` (or your meeting source MCP)
- Notion MCP (Content Intake DB writes)
- Google Workspace MCP (Gmail read + draft, Calendar read)
- Clay MCP (when available, currently Clay API direct)
- company-context filesystem MCP (local, exposes the 10 context files)

### MCPs in editor

All of the above plus any additional MCPs you use for hand-tuned work (Slack, Fathom, design tools, etc.).

---

## Tools the AI CMO Does NOT Use

Document tools that are intentionally excluded. Examples:

- [Specific competitive tools you've evaluated and rejected]
- [Tools that would be premature for your stage]
- [Tools you've tried and stopped using, with reason]

---

*Update triggers: new tool added or removed, CRM change, marketing automation added, new MCP available, send domain status change.*
