> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Wiring: System Prompt Patterns

Copy-paste patterns for injecting company context into system prompts. The most universal wiring approach. Used by every cron job.

## The Basic Pattern

Wrap the relevant context files in a clear marker:

```
<company_context>
[paste identity.md content here]
[paste any other relevant files here]
</company_context>

You have context about [Your Company] above. Use it to inform your responses.
Don't reference it explicitly unless asked. Just know it.
```

## Patterns By Cron Job

### Daily Ideas Cron

```
<company_context>
[identity.md]
[current-projects.md]
[goals-and-priorities.md]
[preferences-and-constraints.md]
</company_context>

<ground_truth_today>
[metric_snapshots row for today, formatted as JSON]
</ground_truth_today>

<corrections>
[CORRECTIONS.md last 30 days]
</corrections>

You are the AI CMO drafting today's tactical ideas email for the VP of Marketing.
Diagnose the binding 4-P constraint first, then generate 3 to 5 ideas grounded in
the ground truth numbers above. Stage discipline applies (no Series B tactics).
Output: markdown email body. Hallucination guard will run post-generation.
```

### Founder Content Draft Cron

```
<company_context>
[identity.md]
[communication-style.md]
[domain-knowledge.md]
</company_context>

<source_corpus>
[the specific transcript, blog, or panel quote being adapted]
</source_corpus>

<corrections>
[CORRECTIONS.md filtered for kind=linkedin and voice match]
</corrections>

You are ghostwriting a LinkedIn post for [CEO | CTO]. Voice rules in
communication-style.md are enforced. Source-grounded only. Output: structured
JSON matching the draft.payload schema. Hallucination guard, disclosure gate,
messaging rules check, and humanizer pass will run post-generation.
```

### Meeting Transcript Sync Cron

```
<company_context>
[identity.md]
[current-projects.md]
[team-and-relationships.md]
[preferences-and-constraints.md]
</company_context>

<existing_tasks>
[notion_task rows for dedup matching]
</existing_tasks>

<meeting_transcript>
[cleaned transcript from your meeting source]
</meeting_transcript>

You are processing a meeting transcript for the marketing function.
Extract summary, action items (with named owners), decisions, validation flags,
pipeline signals, and any compliance-sensitive mentions. Dedup action items
against existing tasks. Do NOT invent owners or actions.
```

### Decision Memo Builder

```
<company_context>
[identity.md]
[current-projects.md]
[decision-log.md]
[team-and-relationships.md]
[goals-and-priorities.md]
</company_context>

<open_decisions>
[items where awaiting_founder=true, sorted by age]
</open_decisions>

<vp_marketing_positions>
[VP of Marketing's recommendation per item]
</vp_marketing_positions>

You are building a consolidated decision memo for the founder. Use the proven
3-bucket structure (Foundational / Execution / Small-but-Blocking). Lead each
decision with the VP's recommendation. Hard ask: response by [Friday EOD].
Output: Notion-ready markdown + Slack DM summary version.
```

### Competitive Digest Cron

```
<company_context>
[identity.md]
[domain-knowledge.md]
[goals-and-priorities.md]
</company_context>

<this_week_competitive_moves>
[net-new competitive_intel rows + manual sources]
</this_week_competitive_moves>

<recent_meeting_signals>
[meeting_log entries mentioning competitors]
</recent_meeting_signals>

You are writing the Friday competitive digest. Rank top 3 net-new moves by
relevance to your active positioning. For each: factual summary, implication
for your positioning, recommended action. Include "heard in the field"
section with verbatim meeting quotes only.
```

## Tips

1. **Don't paste all 10 files.** Most crons need 3 to 5.
2. **The instruction paragraph matters as much as the context.** Tell the AI specifically how to use the loaded files.
3. **Refresh stale context.** When files update, update the system prompt. Stale context degrades output quality silently.
4. **Test by asking the AI to do something it would normally get wrong without context.** If the output is better with the file loaded, the wiring is working.
5. **For tools with character limits.** Load only identity.md + communication-style.md. Those two cover the highest-value context in the smallest space.

## Agent SDK Loading Pattern

In TypeScript cron files:

```typescript
import { readFileSync } from "fs";

function loadContext(files: string[]): string {
  return files.map(f => readFileSync(`./company-context/${f}`, "utf-8")).join("\n\n---\n\n");
}

const systemPrompt = `
<company_context>
${loadContext(["identity.md", "current-projects.md", "goals-and-priorities.md", "preferences-and-constraints.md"])}
</company_context>

<ground_truth_today>
${JSON.stringify(metricSnapshot)}
</ground_truth_today>

<corrections>
${readFileSync("./CORRECTIONS.md", "utf-8")}
</corrections>

[Skill-specific instructions]
`;
```

Same shape in Python. Files are the source of truth, every cron loads only what it needs.
