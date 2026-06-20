# EVALUATION_TESTS.md — How We Know the AI CMO Is Working

Three pre-defined tests. Each measures something specific. Each has a clear pass criteria. If the AI CMO fails any of these after 30 days, the system needs adjustment, not expansion.

The point of writing these BEFORE Week 1: define the bar, then ship, then measure. No moving goalposts.

---

## Test 1: Voice Unblind Test

### What this measures

Whether your founder can distinguish AI-drafted content from human-drafted content. If they can, voice fingerprinting is broken. If they can't, ship.

### When to run

30 days after the founder-content-drafts cron is live (so 8 to 12 drafted posts on record).

### How to run

1. Select 5 LinkedIn drafts attributed to the founder where status in ("sent", "approved"). Three drafted by AI CMO, two drafted by hand (or paste in real prior founder posts if needed).
2. Strip metadata. Just body text.
3. Show founder via Slack DM: "Which of these did you write or would you have written? Which feel off?"
4. Record classifications.

### Pass criteria

- **Pass:** Founder correctly identifies 2 or fewer out of 3 AI drafts as AI. Random guessing is ~50%. If at or near that, we're at human-quality voice match.
- **Fail:** Founder identifies all 3 AI drafts as AI, OR says "none of these sound like me" about any.

### What happens on fail

- Append CORRECTIONS.md with founder's specific feedback
- Update communication-style.md if new rule emerges
- Update founder-content-draft.md voice fingerprint validator
- Re-test in 14 days

---

## Test 2: Number Accuracy Backtest (Hallucination Guard)

### What this measures

Whether the hallucination guard catches the number errors we know exist in historical drafts. The most important defensive layer.

### When to run

End of Week 2 (when guard is live but before any external sends).

### How to run

1. Pull 20 historical content drafts from your existing content.
2. Before running guard, manually annotate each with known issues:
   - Wrong ARR figures
   - Wrong customer counts
   - Wrong founder titles
   - Invented quotes
   - Misattributed deals
   - (Some drafts will have zero issues. Controls.)
3. Run hallucination guard against all 20.
4. Compare verdicts to annotations.

### Pass criteria

- **Pass:** Catches 90%+ of known issues. False positive rate under 20% on clean drafts.
- **Fail:** Misses more than 2 known issues OR over-flags more than 4 clean drafts.

### What happens on fail

- Identify which class of error was missed
- Tighten regex patterns in hallucination-guard.md Stage 1
- Add missed cases to ground-truth lock
- Re-test

---

## Test 3: Founder Decision Velocity Baseline

### What this measures

Whether the bundled decision memo pattern reduces time-to-decision on stalled items. The proven pattern works once. The AI CMO automates it. We need to confirm it scales.

### When to run

Baseline measurement: NOW, before any AI CMO crons.
Measurement 1: 30 days after decision-memo-builder is live.
Measurement 2: 60 days after.

### How to measure

#### Baseline

From your current open items, list every one with `awaiting_founder = true` or equivalent. For each:

- Item name
- Date first raised
- Days outstanding as of today

Compute median days outstanding. That's baseline.

#### Measurement after AI CMO live

Same items. Same calculation. For new items raised after AI CMO live:

- Date raised
- Date founder responded
- Days to response

For items resolved via bundled memo: which memo, send date, response date.

### Pass criteria

- **Pass:** Median days outstanding drops 40%+ within 60 days. Stalled-items count (>10 days) drops 30%+.
- **Fail:** No improvement after 60 days, OR founder ignores bundled memos at same rate as Slack DMs.

### What happens on fail

This is the most concerning failure mode. It would mean the AI CMO can't solve the founder's bandwidth problem.

- Direct conversation with founder. Is the format wrong? Timing? Cognitive load?
- Try alternates: shorter memos (2 to 3 decisions max), different cadence, different delivery
- If nothing moves velocity: the AI CMO needs to route more decisions to non-founder execs and accept strategic decisions will continue to stall

---

## How these tests get run

| Test | Trigger | Owner | Format |
|---|---|---|---|
| 1. Voice unblind | 30 days after founder-content cron | VP selects drafts, founder judges | Slack exchange, results in CORRECTIONS.md |
| 2. Number accuracy backtest | End of Week 2 | VP annotates, AI CMO runs guard | Script in scripts/hallucination-backtest.ts |
| 3. Founder decision velocity | 30 + 60 days after AI CMO live | VP tracks, AI CMO auto-records | Dashboard widget + monthly report |

Each test logs to audit_log. Each has its own outcome row in evaluation_test table.

---

## What we are NOT testing in v1

- Dashboard usability with other team members (schedule when bandwidth allows)
- Pipeline impact attribution (need 90+ days of clean data)
- ROI (premature until we know what's working)
- Long-term founder content engagement (need 8+ weeks of consistent cadence)

These get added to a quarterly evaluation tests file.

---

*Update as tests get run and outcomes land.*
