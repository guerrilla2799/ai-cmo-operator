> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Cost Control — Capping the AI CMO's Monthly Spend

Estimated monthly Anthropic API cost: $60 to $80. A runaway bug could turn that into $5,000 in a day. This document defines the controls that prevent that.

---

## The risk

Three failure modes can blow up spend:

1. **Cron retry loop.** A cron fails, retries with backoff, fails again, repeats. If retry logic is wrong, hundreds of repeats per hour.
2. **Tool call explosion.** A skill calls an MCP tool, gets back data that triggers another tool call, infinitely. Each tool call invokes Claude.
3. **Context window inflation.** A cron loads progressively more context (CORRECTIONS.md grows, meeting_log accumulates), running Opus on a 500K-token prompt daily. Cost climbs silently.

Anthropic doesn't have a built-in monthly cap. We build our own.

---

## Three layers of control

### Layer 1: Per-cron token budget

Every cron has a declared token budget per run. Tracked in `llm_cost_log`:

```sql
CREATE TABLE llm_cost_log (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  client_id TEXT NOT NULL,
  cron_name TEXT NOT NULL,
  model TEXT NOT NULL,
  input_tokens INTEGER NOT NULL,
  output_tokens INTEGER NOT NULL,
  cache_creation_tokens INTEGER DEFAULT 0,
  cache_read_tokens INTEGER DEFAULT 0,
  cost_usd DECIMAL(10, 6),
  invoked_at TIMESTAMP DEFAULT NOW(),
  duration_ms INTEGER,
  outcome TEXT,
  error_message TEXT
);
```

If a single run exceeds budget by 5x, the cron is auto-paused (Layer 1 kill switch).

| Cron | Budget per run | Model |
|---|---|---|
| daily-ideas | $0.30 | Haiku |
| slack-summary | $0.05 | Haiku |
| founder-content-drafts | $1.50 per draft | Opus |
| granola-notion-sync | $2.00 per meeting | Opus |
| competitive-digest | $0.40 | Sonnet |
| pmf-assessment-weekly | $0.40 | Sonnet |
| decision-memo-builder | $1.00 per memo | Opus |
| PMM skills | $1.50 each | Opus |

A single run that hits 5x budget is a signal. Either context exploded or cron is looping.

### Layer 2: Daily total cap

Sum of all crons in a 24-hour window. Hard cap: $25/day. Well above expected $2 to $3/day average. If we hit $25, something is wrong.

```sql
SELECT SUM(cost_usd) FROM llm_cost_log WHERE invoked_at > NOW() - INTERVAL '24 hours';
```

When this query returns > $25, the next cron auto-pauses globally (Layer 2 kill switch). Slack alert fires.

### Layer 3: Monthly cap

Sum of all crons in current calendar month. Soft cap: $200/month. Hard cap: $500/month.

| Threshold | Action |
|---|---|
| 50% of soft cap ($100) | Slack alert: "AI CMO monthly spend at 50% of soft cap." |
| Soft cap reached ($200) | Slack alert + flag for review. Crons continue. |
| 80% of hard cap ($400) | Slack alert + auto-pause non-critical crons (PMM, competitive digest). Critical crons (daily ideas, granola sync) continue. |
| Hard cap reached ($500) | Global pause. All crons stop. Human must explicitly unpause. |

---

## How costs get tracked

Every Claude API call logs to `llm_cost_log`. Wrap the Anthropic SDK call:

```typescript
async function callClaude(options: { model: string; messages: Message[]; max_tokens: number; cron_name: string; }) {
  const start = Date.now();

  const response = await anthropic.messages.create({
    model: options.model,
    messages: options.messages,
    max_tokens: options.max_tokens,
  });

  const duration_ms = Date.now() - start;

  const costPerInputToken = COST_TABLE[options.model].input;
  const costPerOutputToken = COST_TABLE[options.model].output;
  const cost_usd =
    (response.usage.input_tokens * costPerInputToken) +
    (response.usage.output_tokens * costPerOutputToken) +
    ((response.usage.cache_creation_input_tokens ?? 0) * COST_TABLE[options.model].cache_creation) +
    ((response.usage.cache_read_input_tokens ?? 0) * COST_TABLE[options.model].cache_read);

  await db.insert(llmCostLog).values({
    client_id: "[your-company-id]",
    cron_name: options.cron_name,
    model: options.model,
    input_tokens: response.usage.input_tokens,
    output_tokens: response.usage.output_tokens,
    cache_creation_tokens: response.usage.cache_creation_input_tokens ?? 0,
    cache_read_tokens: response.usage.cache_read_input_tokens ?? 0,
    cost_usd,
    duration_ms,
    outcome: "success",
  });

  return response;
}
```

Cost table (verify against current Anthropic pricing before launch):

```typescript
const COST_TABLE = {
  "claude-haiku-4-5":     { input: 0.000001, output: 0.000005, cache_creation: 0.00000125, cache_read: 0.0000001 },
  "claude-sonnet-4-6":    { input: 0.000003, output: 0.000015, cache_creation: 0.00000375, cache_read: 0.0000003 },
  "claude-opus-4-7-[1m]": { input: 0.000015, output: 0.000075, cache_creation: 0.0000188, cache_read: 0.0000015 },
};
```

---

## Dashboard widget

Line chart: "AI CMO spend this month, by day."

Number widget: month-to-date spend with soft/hard cap bars.

```
AI CMO Spend (Current Month)
$73.20 / $200 soft cap / $500 hard cap
[==========                         ]
On track for ~$87/mo (Day 22 of 30)
```

Color bands: green under 50% of soft cap, yellow 50% to 100%, orange 100% to 80% of hard cap, red over 80% of hard cap.

---

## Alerts

Slack to #ai-cmo:

| Trigger | Message |
|---|---|
| Single cron exceeds 5x its budget | "🟡 Cron `{cron_name}` cost ${actual} (budget ${expected}). Investigating." |
| Daily total > $25 | "🟠 AI CMO daily spend ${actual}. Above $25 cap. Auto-pausing global." |
| Monthly 50% of soft cap | "AI CMO monthly spend at 50% of soft cap." |
| Monthly soft cap hit | "AI CMO monthly spend hit soft cap (${actual})." |
| Monthly 80% of hard cap | "🟠 AI CMO monthly spend at 80% of hard cap. Pausing non-critical crons." |
| Monthly hard cap hit | "🔴 AI CMO monthly spend hit hard cap. Global pause." |

---

## Optimization triggers

When monthly spend climbs above expected without a corresponding output increase:

1. **Check cache hit rate.** Each call should leverage prompt caching. If cache_read_tokens / total_input_tokens is below 50%, prompts aren't caching well.
2. **Check context loading.** If a Haiku cron is loading 200K input tokens, the company-context loading rule is being violated. Trim.
3. **Check model tiering.** If Opus is being called for routing or simple analyses, downgrade to Sonnet or Haiku.
4. **Check duplicate calls.** Multiple skills calling the same downstream prompt with the same input should share results via api_cache.

---

## What we do NOT do

- Hardcode a stop button without notifications. Silent pauses are worse than alerts.
- Set the cap so low it pauses on normal usage. Soft cap is 2.5x expected for headroom.
- Allow individual crons to retry indefinitely. Max 3 retries per cron per day.
- Spend money we cannot account for. Every Claude call logs cost.

---

## First-time setup checklist

- [ ] Create `llm_cost_log` table
- [ ] Wrap Anthropic SDK calls with `callClaude` cost tracker
- [ ] Verify cost table constants against current Anthropic pricing
- [ ] Set up daily total cap query
- [ ] Set up monthly cap query
- [ ] Wire Slack alerts for each threshold
- [ ] Add the cost widget to dashboard
- [ ] Test by manually inserting fake high-cost rows and verifying alerts fire
