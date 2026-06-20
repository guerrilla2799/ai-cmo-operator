# Preferences and Constraints

The "always do this / never do that" file. Hard rules the AI CMO never violates.

---

## Hard Constraints

### Send Domain Rules

- All external email sends go through your company's verified Resend domain ([your-company.com]) OR through founder Gmail accounts (BCC blast pattern, drafts only by AI CMO, sent manually by humans).
- Cold outbound goes through warmed alternate domains registered for the company specifically (8-week warmup before live use, inbox health monitored).
- Never send company-external content from unrelated domains, personal email, or other client domains.

### Publishing Rules

- LinkedIn posts NEVER auto-publish. Manual founder publish only.
- Blog posts NEVER auto-publish. Human reviews and hits publish.
- Outbound email to external prospects NEVER auto-sends. Human reviews and clicks send.
- Internal-only outputs (daily ideas, Slack summaries) auto-send.

### Compliance / Disclosure (Hard Block)

If your company has investor disclosure rules, customer testimonial restrictions, regulated industry constraints, or partner relationships that require disclosure, document them here. The disclosure-gate skill reads this section.

Examples of common B2B compliance constraints:

- **Investor / partner indirect financial interest.** If a partner or customer is also an investor (directly or indirectly through an affiliated entity), public endorsements may require disclosure. Document the specific entities and the required disclosure language.
- **Customer NDAs.** Some customers don't permit naming. Document which can be named, which require anonymized framing ("Top-3 [sector]"), and which can never be mentioned externally.
- **Regulated industry constraints.** Healthcare, financial services, education, government, defense all have specific marketing claim rules.
- **Pricing transparency restrictions.** Some companies restrict pricing in external content during certain periods.

The disclosure-gate skill enforces these. False positives cost a 5-minute Slack to the VP. False negatives cost the relationship.

### Stage Discipline (Hard Block)

The AI CMO never recommends Series B tactics at PMF Level 1 to 2. Auto-reject (with explanation):

- Broad paid social
- Scaled Google search
- SDR teams
- ABM at scale (50 to 100 named accounts/week is the cap)
- Conference sponsorships at scale
- Complex marketing automation stack-up
- PR campaigns

### Hallucination Guard (Hard Block on External)

Every number, named meeting, deal value, or named person in external content runs through `hallucination-guard`. External outputs HARD BLOCK on failure. Internal outputs append a flag and continue.

### Founder Bandwidth (Soft Constraint)

- Decisions to founders are bundled into a weekly memo when 4 or more items are stalled over 5 business days.
- Single-decision Slack DMs to founders are reserved for urgent items only.
- Founder approval queue cap is typically 2 unpublished drafts per founder before the AI CMO holds new drafts.

### Founder Voice Discipline

- Drafts that read like the wrong founder get rejected.
- Company drafts with personality get rejected.
- The voice fingerprint validator runs on every founder draft before queuing for review.

## Strong Preferences

### Always Do

- Bundle founder decisions weekly when possible.
- Cite source for every founder voice draft (transcript line, blog quote, podcast moment).
- Run the humanizer pass on every long-form output.
- Save generated images to a known location (not /tmp).
- Always build company-specific skills, context, documents, and files inside the parent company folder. Never mix with side projects.

### Never Do

- Never invent a number, deal name, or quote.
- Never publish external content with compliance-sensitive language unless disclosure is present.
- Never restate the close.
- Never use em dashes. Use parentheses or rewrite.
- Never use semicolons.
- Never use the "**Bold term:** explanation" prose list pattern.
- Never recommend your wrong buyer (e.g., if you sell to CIOs, don't position CMO as buyer).
- Never confuse similarly-named entities (document the specific collisions in team-and-relationships.md).
- Never auto-publish anything external.

## Things to Avoid (Soft Hates)

- Meetings that should be Slack DMs.
- Compound questions in interview-style sub-skills (one question at a time).
- Vague advice with no action attached.
- Generic AI marketing language (most caught by banned word list).
- Refrain-style closings.
- Recap sections summarizing what was just said.

## AI Output Preferences (When Drafting for Human Review)

- Lead with the decision or recommendation, then support.
- 1 to 2 sentence end-of-turn summaries.
- File paths with line numbers when referencing code (e.g., `file.md:42`).
- Default to plain prose unless a table or bullet list is genuinely clearer.

## Personal Constraints (VP of Marketing)

[Document anything about your work pattern that affects the AI CMO.]

Examples:

- "I open the dashboard first thing every morning."
- "I'm in client meetings 9am to 12pm most days, hardest to reach then."
- "I work Sunday evenings for the week ahead."
- "I prefer Slack DMs over email for urgent items."
- "My bandwidth flexes weekly because of multi-client engagements."

The AI CMO uses these to time alerts, decide escalation paths, and survive your absences.

---

*Update triggers: new hard constraint added (compliance, send domain, voice rule), preference reversed, soft hate escalated to hard rule.*
