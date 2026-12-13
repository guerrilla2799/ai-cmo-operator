> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../CHANGELOG.md).**

# WEEK_1_SCOPE.md — The Tightened Daily Build Plan

The original Week 1 was "build everything." This is tighter. Three things end to end. Everything else deferred.

Three things in Week 1:

1. Daily ideas email
2. CORRECTIONS.md feedback loop
3. Disclosure audit script

Plus operational defenses (backup, kill switch, cost control) wired BEFORE any cron fires.

Not in Week 1: custom dashboard, Granola sync, Slack summary, founder content drafts, PMF assessment, PMM skills.

---

## Pre-Week 1: Day 0 (must complete first)

Validate per VALIDATION_CHECKLIST.md. Generate tokens. Verify DNS access.

If any blocking issue, halt and resolve before Day 1.

---

## Day 1: Schema + Resend verified + git backup

**Morning (3 hours):**

- Set up Supabase project
- Apply Drizzle schema from `schema/company.ts`. Only the 8 tables Week 1 needs: companies, api_cache, metric_snapshots, audit_log, draft, manual_override, llm_cost_log, cron_pauses.
- Configure env vars in Netlify + Supabase Edge Functions

**Afternoon (2 hours):**

- Verify Resend `your-company.com` domain. Add SPF, DKIM, DMARC records to DNS. Wait for propagation (up to 24h).
- Test send: send a test email from `cmo@your-company.com` to yourself. Confirm receipt.
- Set up git backup per operator/backup-strategy.md. Initial commit and push to private repo.

**End of Day 1 win:**

Schema deployed. Resend verified. Backup running. Repository pushed.

---

## Day 2: CRM CSV importer + day-zero data ingestion

**Morning (3 hours):**

- Build the CRM CSV importer script: `scripts/import-crm-csv.ts`. Reads a CSV from a known location, normalizes, upserts into Postgres. Computes pipeline non-founder vs total, design partners, founder reach (manual paste fields).
- Test with a real CSV export from your CRM. Verify counts match.

**Afternoon (3 hours):**

- Ingest historical data per BUILD_PROMPT.md "DAY-ZERO DATA" section. Re-runnable normalization script.
- Manually compute the first metric_snapshots row. This populates the dashboard's first data point.
- Add company-context filesystem MCP to `~/.claude/settings.json`. Test by asking Claude to read identity.md.

**End of Day 2 win:**

Your historical data is in Postgres. First metric_snapshots row exists. company-context MCP working in editor.

---

## Day 3: daily-refresh cron + cost control

**Morning (3 hours):**

- Build `cron/daily-refresh.ts`. Pulls CRM (CSV importer), computes new metric_snapshots row, writes to Postgres, warms caches.
- Schedule via Supabase cron at 06:00.
- Test by triggering manually. Verify new row in metric_snapshots.

**Afternoon (3 hours):**

- Implement cost control per operator/cost-control.md. Wrap Anthropic SDK calls with callClaude cost tracker.
- Create llm_cost_log table. Verify cost table constants.
- Test by making a manual API call. Verify llm_cost_log row created.
- Set up kill switch per operator/kill-switch.md. Create cron_pauses table. Add env var check to all crons.

**End of Day 3 win:**

daily-refresh runs autonomously. Every Claude call now tracks cost. Kill switch ready.

---

## Day 4: daily-ideas-email cron + hallucination guard

**Morning (4 hours):**

- Build hallucination-guard skill per skills/hallucination-guard.md. Stage 1 regex extraction, Stage 2 Haiku classification.
- Define ground-truth lock in companies.voice_overrides.
- Test guard against 5 manual drafts (2 with known errors). Verify it catches them.

**Afternoon (3 hours):**

- Build daily-ideas skill per skills/daily-ideas.md. Load 4 company-context files. Compose prompt per prompts/daily-ideas.md. Run hallucination guard post-generation.
- Wire to Resend. Send to `cmo@your-company.com` → VP of Marketing.
- Test by triggering manually. Receive email. Verify content makes sense.
- Schedule cron at 07:00 M-F.

**End of Day 4 win:**

daily-ideas cron deployed. First scheduled email lands tomorrow morning.

---

## Day 5: CORRECTIONS feedback loop + disclosure audit script

**Morning (3 hours):**

- Set up Resend inbound webhook. Replies to daily ideas email get captured.
- Build the reply → CORRECTIONS.md classifier. Topic classification (voice / messaging / process / integration), append to CORRECTIONS.md with timestamp.
- Test by replying to your daily ideas email. Verify the correction lands in CORRECTIONS.md.
- Adjust next morning's prompt to include the new correction.

**Afternoon (3 hours):**

- Build disclosure-audit script per `scripts/disclosure-audit.ts`. Scans your content folder for compliance-sensitive entity mentions without disclosure language.
- Run against historical content. Each catch becomes a CORRECTIONS.md entry.
- Schedule weekly Friday run.

**End of Day 5 win:**

The full Week 1 loop is complete. Daily ideas land Monday at 07:00. You reply with a correction Tuesday. Wednesday's email reflects the correction. Disclosure audit runs Friday.

---

## End of Week 1 success criteria

By Monday morning of Week 2:

- [ ] First real daily ideas email landed Monday 7am of Week 2
- [ ] Email was hallucination-validated, voice-correct
- [ ] You replied to the email with a correction
- [ ] Wednesday's email reflected the correction (loop closed)
- [ ] Total Anthropic spend Week 1 under $5 (small volume)
- [ ] Backup git push runs daily
- [ ] Kill switch tested manually
- [ ] No external content sent (only internal email to VP)
- [ ] llm_cost_log populated with every API call

---

## What you DON'T do in Week 1

These are deferred. Resist the urge.

- Custom dashboard. The daily ideas email IS the dashboard for now.
- Granola to Notion sync. Week 2.
- Slack summary. Week 2.
- Founder content drafts. Week 3.
- PMF assessment. Week 4.
- PMM skills. Week 3 + 4.
- 5-domain assessment card. Week 4.
- Event followup orchestrator. As needed, post-Week 4.

The SaaStr 10K lesson: it accreted from "a dashboard to stop copy-pasting numbers." Yours should too. Daily ideas first. Slack second. Granola third. Dashboard maybe never if the emails carry it.

---

## Week 2 preview

Once Week 1 lands:

- Granola to Notion sync (Claude Agent SDK pattern, see MCP_CONFIG.md)
- Slack summary cron
- Run the number accuracy backtest (EVALUATION_TESTS.md Test 2)
- 30-day labeling phase begins: review every output yes/no, fix the process not the output

---

## Common Week 1 mistakes

1. **Building the dashboard first.** Defer. The email is enough until you know what to show.
2. **Skipping the hallucination guard.** Build it before the first AI send. SaaStr's "bad context equals bad output" lesson.
3. **Auto-sending external content.** Week 1 is internal-only. Don't get clever.
4. **Loading all 10 context files into every cron.** Daily ideas needs 4. Loading all 10 dilutes the prompt.
5. **Treating the CORRECTIONS feedback loop as optional.** It's the compounding loop. Without it the agent stays at day-1 quality.

---

*Day 1 starts after VALIDATION_CHECKLIST.md is resolved. Don't start before.*
