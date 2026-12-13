> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Additional Skills — Short Specs

The skills below are specified at a high level. Build full skill files following the schema in [INDEX.md](INDEX.md) as you implement.

---

## pipeline-diagnostic

**Trigger:** Manual ("diagnose pipeline")
**Load context:** identity, current-projects, goals-and-priorities, domain-knowledge, decision-log
**Ends with:** Exec-memo draft written to draft (kind=exec_memo)
**Model:** Opus

Takes current pipeline funnel, identifies bottleneck stage, names which P (Persona/Problem/Promise/Product) is the constraint at that stage, recommends 3 experiments to validate the fix.

Prompt anchors: "Diagnose before you prescribe — name the 4-P constraint by stage." "Pre-PMF channel priority stack only." "Use ground-truth pipeline numbers, not estimates."

## 4ps-diagnosis

**Trigger:** Sub-skill called by pmf-assessment + pipeline-diagnostic
**Load context:** identity, goals-and-priorities, domain-knowledge
**Ends with:** Returns `{constraint, confidence: 0.0–1.0, rationale}`
**Model:** Sonnet

Looks at: meeting transcripts last 14 days, inbound message-market-fit rate, conversion drop-off stage, content engagement quality. Identifies most likely binding constraint.

Requires confidence ≥0.7 to ship a diagnosis. Below that: "diagnosis inconclusive, need more signal."

## event-followup-orchestrator

**Trigger:** Event-triggered (T-7 days, T-day-of, T+1 day)
**Load context:** identity, current-projects, team-and-relationships, communication-style
**Ends with:** Drafts for thank-you email, LinkedIn recap (multiple voices), Notion follow-up tasks, post-event recap blog stub
**Model:** Opus

For each event in event_pipeline:

- T-7: invite tracker check, RSVP attrition risk, T-7 reminder drafts
- T-day-of: day-of message + reminder + arrival logistics
- T+1: thank-you email (founder voice), LinkedIn recap posts (CEO + CTO + company), follow-up task list, recap blog stub

Hard gates: disclosure gate on every compliance-sensitive mention, LinkedIn recap drafts include hook variants, tag-everyone strategy with verification, post-event LinkedIn DM connections before email blast (sequencing matters).

## exec-outreach-list

**Trigger:** Manual ("exec outreach list for [event]")
**Load context:** identity, team-and-relationships, current-projects, domain-knowledge
**Ends with:** CSV in scripts/output/ + Notion task created
**Model:** Sonnet

Pulls from: stakeholder map, founder networks, advisor introductions, prior event RSVPs.

Builds tiered list:

- Tier 1: Direct buyer contacts at target accounts (highest ICP score)
- Tier 2: Secondary buyers at target accounts
- Tier 3: Warm introducers (alumni, advisors, co-speakers)

10-point ICP scoring applied per domain-knowledge.md.

## humanizer-pass

**Trigger:** Sub-skill called by every long-form content skill
**Load context:** communication-style
**Ends with:** Rewritten text + AI-tell removal log
**Model:** Sonnet

Removes AI tells per your writing style guide. Hierarchy:

- Your voice guide > humanizer rules (humanizer is the floor, not the target)

For founder voice content: preserve named-meeting density, document-naming conventions, calmer tone, etc.

## content-intake-router

**Trigger:** Webhook from Notion Content Intake DB on new submission
**Load context:** identity, current-projects, communication-style, preferences-and-constraints
**Ends with:** Content brief drafted, owner assigned, SLA set
**Model:** Sonnet

When someone submits a content request via the Notion form:

1. Parse intake (visible fields → internal triage fields)
2. Score by urgency + ICP fit
3. Route to right pillar
4. Draft brief for whoever owns the content
5. Set SLA per Content Intake spec

## pmm-customer-proof

**Trigger:** Manual ("build customer proof for [customer]") + quarterly review
**Load context:** identity, communication-style, team-and-relationships, preferences-and-constraints, goals-and-priorities
**Ends with:** Customer proof document drafted (anonymized for external, named for investor-only) + Slack ping
**Model:** Opus

Produces customer proof point documents in three modes:

- **External:** anonymized framing (e.g., "a top-five [sector] company")
- **Investor-only:** named, for pitch deck and diligence
- **Sales reference talking points:** named, for 1:1 reference calls
- **Internal enablement:** named, for sales team enablement only

Hard gates: every claim sourced, disclosure gate on investor- or partner-affiliated references, customer quotes verbatim from meeting_log, NDA respect per team-and-relationships.md.

## pmm-enablement

**Trigger:** Manual ("sales one-pager", "demo script", etc.) + quarterly review
**Load context:** identity, communication-style, domain-knowledge, current-projects, preferences-and-constraints
**Ends with:** Enablement document drafted + saved to your Sales Enablement folder + Slack ping
**Model:** Opus

Produces:

- Sales one-pager (leave-behind after first meeting)
- Demo script (talk track for product demo)
- Email templates (first touch, follow-up, second meeting prep)
- Stakeholder map template (multi-threading playbook)
- Pricing conversation script
- Procurement playbook

## pmm-launch

**Trigger:** Manual ("plan launch for [feature]") + when product engineering greenlights a customer-visible capability
**Load context:** identity, communication-style, current-projects, team-and-relationships, domain-knowledge
**Ends with:** Launch playbook drafted + Notion tasks + LinkedIn + email + blog drafts queued + Slack ping
**Model:** Opus

Recurring launch motion. Three tiers:

- Tier 1: Series A close, major product platform shift, marquee customer disclosed reference. Full multi-channel.
- Tier 2: Feature capability launch, partnership expansion. Founder LinkedIn + blog + email.
- Tier 3: Award recognition, conference speaking. Single founder LinkedIn + Slack to team.

For each: pre-launch checklist, day-of sequence (timing of each channel), day +1 amplification, day +7 follow-up content, metrics to track.

## fundraise-narrative-gate

**Trigger:** Sub-skill called by any external draft during fundraise diligence period
**Load context:** identity, goals-and-priorities, domain-knowledge
**Ends with:** Pass | Fail with rationale
**Model:** Sonnet

Validates that external content reinforces your fundraise narrative. Specifically checks for:

- Active playbook framing (not off-narrative)
- Category-defining language
- Proof points anchored in named/anonymized blue-chip logos
- Pipeline-relevance check
- No desperation framing if fundraise is opportunistic

This sub-skill turns off after fundraise close. Set `companies.voice_overrides.fundraise_active = false` to disable.
