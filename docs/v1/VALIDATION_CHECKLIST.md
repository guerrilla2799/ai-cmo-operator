> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../CHANGELOG.md).**

# VALIDATION_CHECKLIST.md — Pre-Week 1 Assumption Checks

Four foundational assumptions. If any come back NO, the Week 1 architecture pivots before code gets written. Estimated total time: 90 minutes if you batch the asks, 1 day if you wait on responses.

---

## Assumption 1: CRM data access

### Why this matters

Every pipeline metric, every daily ideas number, every PMF assessment input flows from your CRM. If you can't pull data reliably, metric_snapshots is broken.

### What to confirm

1. Does your CRM offer an API?
2. If no API, can your ops lead set up a recurring CSV export (weekly minimum, daily preferred)?
3. What fields are exposed (opportunity name, stage, source, amount, close date, contact, account)?
4. Is there a "lead source" field that distinguishes founder-network from non-founder pipeline?

### Who to ask

Your ops lead, via Slack. They own the CRM.

### Question script

```
Quick check before we build the AI CMO dashboard:

1. Does [your CRM] have an API we can pull opps + accounts from? Docs?
2. If no API, can you set up a recurring CSV export of opps to a known location
   (Google Drive, S3, Dropbox)? Weekly minimum, daily preferred.
3. Do we have a "lead source" field that distinguishes founder-network from
   marketing-sourced opps? If not, we need to add one.
```

### Expected answer paths

| Answer | Implication |
|---|---|
| YES API exists | Wire the API. Best case. |
| NO API, YES CSV export | Build CSV ingestion. Weekly or daily refresh. |
| NO API, NO CSV | Manual data entry each Monday. Painful but workable. |
| Lead source field exists | Use it. |
| No lead source field | Add it. Or proxy from account ownership. |

---

## Assumption 2: Meeting transcript coverage for founders

### Why this matters

The granola-to-notion skill is the highest-leverage automation. If founder calendars aren't connected to your transcript source, the AI CMO is blind to every customer touchpoint.

### What to confirm

1. Are founder calendars connected to Granola (or your transcript source)?
2. Are they actually using it on customer calls?
3. Can the VP of Marketing see their meetings? Permission models vary.

### Who to ask

Ops lead first. If unknown, founders directly.

### Question script

```
Quick check: are you both running Granola (or Fathom, etc.) on customer calls?
If yes, can I (or the marketing function) see those transcripts?

Asking because the AI CMO dashboard surfaces meeting action items and validation
flags into Notion. If you're not using it or I can't see meetings, we'll work
around it.
```

### Expected answer paths

| Answer | Implication |
|---|---|
| Both founders use it, VP has access | Best case. Full coverage. |
| Both use it, VP no access | Founders share summaries manually OR grant view-only OR use alternative extraction |
| One uses it, one doesn't | Coverage gap. Surface as missing-signal. |
| Neither uses it | Pivot to manual upload via script or alternative source |

---

## Assumption 3: DNS ownership for Resend verification

### Why this matters

The verified send domain is `cmo@your-company.com`. Resend verification requires DNS record changes (SPF, DKIM, DMARC). If your company doesn't own or can't modify DNS, you can't send AI CMO emails from this domain on Day 1.

### What to confirm

1. Does your company own DNS for your domain?
2. Who can add DNS records?
3. Any conflicts with existing email infrastructure?

### Who to ask

Your CTO or whoever owns engineering infrastructure.

### Question script

```
Infra ask: I'm setting up Resend for AI CMO outbound (cmo@your-company.com for
daily emails to me + drafting for your account). Resend needs SPF + DKIM +
DMARC records added to DNS. Three records, ~10 min.

Can I send you the records when ready? Or do you want to add them yourself?

This won't interfere with existing Gmail-for-Workspace setup — Resend SPF
entries are additive.
```

### Expected answer paths

| Answer | Implication |
|---|---|
| CTO can add records | 10 min on their side, 24h DNS propagation. Ready Day 2. |
| CTO grants VP DNS access | VP adds records. Same timeline. |
| DNS access locked down for days/weeks | Pivot to VP-controlled subdomain (e.g., cmo.ai-cmo-ops.com) |

---

## Assumption 4: Token + access generation

### What to confirm (and self-validate)

| Token | Who generates | Time to acquire |
|---|---|---|
| Notion integration token | You (Notion developer console) | 15 minutes |
| Granola API key | You (Granola dashboard) | 5 minutes |
| Pantry MCP credentials (fallback) | You | If using, ~10 minutes |
| Clay API key | You (Clay account settings) | 5 minutes |
| Slack webhook for #ai-cmo | You (Slack app) | 10 minutes |
| Anthropic API key | You (console.anthropic.com) | 5 minutes |
| Resend API key | You (Resend dashboard) | 5 minutes |
| Supabase service role key | You (Supabase dashboard) | 5 minutes |

For each token, log in, attempt to generate, verify success. Total time ~90 minutes.

Store all in your password manager scoped to "AI CMO." Never commit to git.

### Status

| Token | Generated | Date | Env var |
|---|---|---|---|
| Notion | TBD | TBD | NOTION_TOKEN |
| Granola | TBD | TBD | GRANOLA_TOKEN |
| Clay | TBD | TBD | CLAY_TOKEN |
| Slack | TBD | TBD | SLACK_WEBHOOK |
| Anthropic | TBD | TBD | ANTHROPIC_KEY |
| Resend | TBD | TBD | RESEND_KEY |
| Supabase service role | TBD | TBD | SUPABASE_SERVICE_KEY |

---

## Validation summary

| Assumption | Status | Date validated |
|---|---|---|
| 1. CRM data access | TBD | TBD |
| 2. Meeting transcript coverage | TBD | TBD |
| 3. DNS access | TBD | TBD |
| 4. Token availability | TBD | TBD |

---

## If something blocks

If any assumption fails AND no workable fallback exists, the Week 1 build pauses. Reasonable Week 1-blocking scenarios:

- CRM has neither API nor CSV export AND ops can't manually enter data weekly. Need CRM migration discussion first.
- CTO can't add DNS records for 4+ weeks. Register a VP-controlled subdomain in the meantime.
- Granola/Fathom has zero coverage. Need either founder calendar connection OR alternative transcript source.

Other partial fails are workable. Document the fallback chosen and proceed.

---

*Update as validation lands.*
