> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Success Metrics — How We Know the AI CMO Is Working

The AI CMO serves your company's primary marketing metric. This document defines the AI CMO's own metrics, the scorecard for the system itself.

Without this, you can't tell if the system is working week to week. With it, you can spot decay before it becomes a problem.

---

## Three categories of metrics

### 1. Output Quality

Did the AI CMO produce work you (and your founders) actually used?

| Metric | Target | How measured |
|---|---|---|
| Founder drafts approved without rewrite | 60%+ after 30 days | `draft.status = sent` / total drafts where founder reviewed |
| Founder drafts rewritten significantly | Under 25% | `draft.status = needs_revision` / total |
| Founder drafts killed (rejected wholesale) | Under 15% | `draft.status = killed` / total |
| Daily ideas email opened within 4 hours | 85%+ | Resend open events |
| Daily ideas action items acted on (1 of 3 to 5) | At least 1 per day average | Manual tracking |
| Decision memos producing founder response within 7 days | 75%+ | Compare memo send date to response |
| Granola action items that become Notion tasks you keep | 70%+ | Flag any auto-created task that shouldn't have been |

### 2. Defensive Performance

Did the guards catch what they should have caught?

| Metric | Target | How measured |
|---|---|---|
| Hallucination guard true-positive rate | 90%+ on backtest | Run backtest quarterly |
| Hallucination guard false-positive rate | Under 20% | Same backtest |
| Disclosure gate caught compliance issues before publish | 100% | Disclosure audit script weekly, zero misses |
| Messaging rules check caught banned terms | 100% | Audit your manual review for any "I caught this, you should have" instances |
| Drafts that went external with errors caught after the fact | Zero per quarter | Flag any post-publish correction |

### 3. Human Leverage

Did the AI CMO actually save time?

| Metric | Target | How measured |
|---|---|---|
| Hours per week on content drafting (was 4 to 6) | Under 2 hours after 30 days | Self-reported weekly tally |
| Hours per week on operational coordination | Under 1 hour after 30 days | Self-reported |
| Hours per week on meeting followup synthesis | Under 15 minutes | Self-reported |
| Ad-hoc scripts accumulated | 10+ within 60 days | File count in scripts/ |
| CORRECTIONS.md entries added per week | 2 to 5 (sustainable rate) | Manual count |
| Hours per week MANAGING the AI CMO | Under 3 hours total | Self-reported (per SaaStr lesson: "humans become the bottleneck" if this hits 15+) |

---

## Composite scorecard

A single weekly number to glance at. Weighted average:

| Category | Weight |
|---|---|
| Output Quality | 40% |
| Defensive Performance | 35% |
| Human Leverage | 25% |

Each category scored 0 to 100. Composite 0 to 100. Display on dashboard as "AI CMO Health: 78."

Color bands:

- 80 to 100: Green. Working well, expand carefully.
- 60 to 79: Yellow. Identify what's dragging the score.
- 40 to 59: Red. Pause new skill additions. Fix the foundation.
- Under 40: Stop. Re-validate assumptions.

---

## Lead indicators

These metrics move BEFORE the composite score drops. Watch weekly.

| Lead indicator | Predicts | Threshold |
|---|---|---|
| Founder drafts in `status = needs_revision` for >7 days | Voice drift or messaging rule erosion | More than 3 in queue |
| Daily ideas email open rate dropping week over week | Output quality dropping | 3 consecutive weeks of decline |
| Same-topic CORRECTIONS.md entries 3+ weeks in a row | Class of error not being fixed | Pattern detection |
| Hallucination guard regenerations per day climbing | Prompt drift, ground-truth staleness | More than 2 per cron average |
| Granola sync producing tasks you delete | Action item extraction too aggressive | More than 20% of created tasks deleted within 48h |
| Human time managing AI CMO climbing | SaaStr "humans become bottleneck" failure mode | 4+ hours per week sustained |

---

## What we are NOT measuring

These come up but they're not v1 AI CMO metrics:

- Pipeline closed-won attributable to AI CMO. (Premature. Pipeline cycles are 6 to 12 months. Re-evaluate quarterly.)
- Founder LinkedIn engagement quality. (Content metric, not AI CMO metric.)
- ROI of the AI CMO. (Cost is $60 to $80/mo. ROI is "if it would have taken 4 hours not to build, it pays for itself in a week.")
- "How smart is the AI CMO." (Not measurable.)

---

## Cadence

| Cadence | Reviewed |
|---|---|
| Daily (passive) | Composite score on dashboard. No action unless threshold crossed. |
| Weekly (5 min Friday) | Lead indicators. Flag trending wrong. |
| Monthly (30 min first Monday) | Full scorecard. CORRECTIONS.md trend analysis. Spec updates. |
| Quarterly (2 hours) | Full evaluation tests. Update company-context files. PMM positioning audit. |

---

## What success looks like at 90 days

- Composite score 75+ sustained for 4 weeks.
- Founder drafts approved without rewrite at 60%+.
- Hallucination guard zero misses on external sends.
- Disclosure gate zero misses on compliance references.
- Your time on operational/content work dropped by at least 50% from baseline.
- Founder decision velocity median dropped by at least 40%.
- 15+ ad-hoc scripts in scripts/ folder.
- 30+ CORRECTIONS.md entries (sign the loop is working).

If any of those aren't hit at 90 days, dig into which category is dragging and fix before adding skills.
