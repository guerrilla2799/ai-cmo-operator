> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Kill Switch — How to Stop the AI CMO Fast

When something goes wrong, the AI CMO needs to stop within minutes, not hours. Three layers of stopping in order of speed and severity.

---

## When to use the kill switch

Stop the AI CMO if:

- It sends an inappropriate email externally (rare, gates should prevent).
- It hallucinates badly to a founder or customer.
- It auto-creates wrong Notion tasks that pile up.
- It starts retrying a broken cron in an infinite loop and burning API spend.
- A security incident requires shutting down integrations.
- A founder requests it for any reason.

Do NOT use the kill switch for:

- Routine prompt tuning. Use CORRECTIONS.md.
- Single bad output. The hallucination guard or disclosure gate should have caught it. If they didn't, fix the guard.
- "I want a break." Just don't open the dashboard.

---

## Layer 1: Per-cron pause (fastest, surgical)

Stop a single cron. Others keep running.

### Mechanism

A `cron_pauses` table in Postgres:

```sql
CREATE TABLE cron_pauses (
  cron_name TEXT PRIMARY KEY,
  paused BOOLEAN NOT NULL DEFAULT false,
  paused_at TIMESTAMP,
  paused_by TEXT,
  reason TEXT,
  unpause_at TIMESTAMP
);
```

Every cron checks `cron_pauses` at the top of its run. If `paused = true`, the cron exits immediately with an audit_log entry.

### How to pause

```bash
npx tsx scripts/pause-cron.ts founder-content-drafts "voice issue, fixing"
```

### How to unpause

```bash
npx tsx scripts/unpause-cron.ts founder-content-drafts
```

### Auto-unpause

If `unpause_at` is set, the next cron check unpauses automatically:

```bash
npx tsx scripts/pause-cron.ts founder-content-drafts "investigating" --until "2 hours"
```

---

## Layer 2: Global pause (broader, still fast)

Stop ALL AI CMO crons. Internal-only outputs stop too. Used when something feels off and you want to think.

### Mechanism

Env var checked at the top of every cron:

```typescript
if (process.env.AI_CMO_PAUSE === "true") {
  console.log("AI CMO globally paused. Exiting cron.");
  await auditLog({ action: "cron_skipped_global_pause", payload: { cron: CRON_NAME } });
  process.exit(0);
}
```

### How to set

```bash
# Netlify
netlify env:set AI_CMO_PAUSE true --scope production

# Supabase Edge Functions
supabase secrets set AI_CMO_PAUSE=true
```

Takes effect on next cron invocation.

### Safety net: also flip in Postgres

For belt-and-suspenders, also update `companies.voice_overrides.global_pause = true` in Postgres. Every cron checks BOTH env var AND Postgres flag. Either being true halts.

```sql
UPDATE companies SET voice_overrides = jsonb_set(voice_overrides, '{global_pause}', 'true') WHERE id = '[your-company-id]';
```

If env var management is slow (Netlify deploy delays), Postgres is instant.

### Unpause

Reverse both. Verify with audit_log that no crons ran during the pause window.

---

## Layer 3: Emergency shutdown (slowest, nuclear)

Disconnect from all integrations entirely. Used for security incidents.

### Steps

1. Rotate every API token in 1Password (Anthropic, Notion, Granola, Clay, Resend, Supabase, Slack webhook). Old tokens dead even if leaked.
2. Pause Netlify functions (or Supabase Edge Functions). Cron jobs cannot run.
3. Set `AI_CMO_PAUSE=true` in env AND Postgres.
4. Update Slack webhook to a quarantine channel.
5. If suspected breach: rotate Supabase service role key. Verify no unauthorized writes in audit_log.

### Recovery

1. Investigate. Document in CORRECTIONS.md with a security incident entry.
2. Generate new tokens.
3. Update env vars and Postgres flags.
4. Re-enable Netlify functions.
5. Test with a single dry-run cron before going back to schedule.
6. Set `AI_CMO_PAUSE=false`.

---

## Notifications when paused

When any layer kills a cron:

| Pause type | Notification |
|---|---|
| Layer 1 single cron paused | Slack to #ai-cmo: "🟡 Cron paused: founder-content-drafts. Reason: X." |
| Layer 1 cron skipped due to existing pause | Audit log entry only. |
| Layer 2 global pause set | Slack: "🟠 AI CMO globally paused. Reason: X." |
| Layer 2 cron skipped due to global pause | Audit log only. |
| Layer 3 emergency shutdown | Slack to #ai-cmo + email + audit log. "🔴 AI CMO emergency shutdown initiated." |

---

## Health check (automated)

A separate cron, `health-check`, runs every 15 minutes:

- Postgres reachable
- Anthropic API key valid (cheap test call)
- Resend API responding
- Notion, Granola, Slack webhook reachable
- No cron failing repeatedly (3+ consecutive failures triggers alert)
- Cost ceiling not breached (see cost-control.md)

If any check fails: Slack-ping #ai-cmo with failure detail. Does NOT auto-pause (human call). Surfaces signal fast.

---

## What to do if the human is unavailable

If the VP is on vacation, sick, or unavailable AND something goes wrong:

- Backup human (ops lead or founder) has Slack access to #ai-cmo.
- Backup has access to Supabase project to flip the global pause flag.
- Backup does NOT have direct access to env vars or token rotation.
- For emergency security shutdown, backup pauses via Postgres but cannot rotate tokens.

Brief the backup on the global pause Postgres command during Week 2 of operation.

---

## First-time setup checklist

- [ ] Create `cron_pauses` table in Postgres
- [ ] Add `pause_cron` and `unpause_cron` Postgres functions
- [ ] Write `scripts/pause-cron.ts` and `scripts/unpause-cron.ts`
- [ ] Add env var check to every cron (`AI_CMO_PAUSE`)
- [ ] Add Postgres `voice_overrides.global_pause` check to every cron
- [ ] Add `health-check` cron running every 15 minutes
- [ ] Brief backup human on pause commands
- [ ] Test by pausing each layer manually and verifying behavior
