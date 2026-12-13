> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Skills Index — AI CMO Operator

Skills are packaged, reusable workflows the AI CMO invokes. Each skill ends in an **action** (file written, draft created, Notion task updated, email queued), never just advice. Pattern source: Sabrina Ramonov, "Claude Code doesn't chat. It acts."

The AI CMO uses a parent-orchestrator + specialist sub-agents architecture (Nate Herk pattern). The orchestrator's only job is to route to the right skill.

---

## How skills load

| Layer | Where | When loaded |
|---|---|---|
| Identity | `OPERATOR.md` | Every session start (immutable playbook) |
| Corrections | `CORRECTIONS.md` | Every session start (mutable notes) |
| Skill registry | this file | Every session start |
| Skill body | `skills/<name>.md` | On invocation |
| Voice guides | `company-context/communication-style.md` | Loaded by content skills |

---

## Skills (production)

| Skill | Mode | Action it ends with |
|---|---|---|
| `daily-ideas` | Autonomous (cron) | Email sent + draft archived |
| `founder-content-draft` | Autonomous (cron) | Draft saved to `draft` table, Slack ping |
| `disclosure-gate` | Sub-skill (called by content skills) | Pass/fail flag + suggested disclosure language |
| `messaging-rules-check` | Sub-skill | Pass/fail + violation log to `messaging_violation` |
| `hallucination-guard` | Sub-skill | Pass/fail + diff vs ground truth |
| `humanizer-pass` | Sub-skill | Rewritten text + AI-tell removal log |
| `pmf-assessment` | On-demand | Score row written to `pmf_assessment` |
| `4ps-diagnosis` | On-demand | Diagnosis written to dashboard + Slack |
| `pipeline-diagnostic` | On-demand | Funnel analysis written to `draft` (exec-memo kind) |
| `competitive-digest` | Autonomous (cron) | 3 net-new moves + positioning implications emailed |
| `decision-memo-builder` | On-demand | Consolidated decision memo (Slack-ready) |
| `event-followup-orchestrator` | Autonomous (event-triggered) | Thank-you drafts + LinkedIn recap drafts + Notion tasks |
| `granola-to-notion` | Autonomous (cron) | Notion tasks created from meeting action items |
| `exec-outreach-list` | On-demand | CSV of who founders should meet at next event |

## Skills (PMM motion)

| Skill | Mode | Action it ends with |
|---|---|---|
| `pmm-positioning` | On-demand + quarterly | Master messaging doc updated + audit report |
| `pmm-battlecard` | On-demand + auto-trigger | Named competitor battlecard saved + draft row |
| `pmm-customer-proof` | On-demand + quarterly | Customer proof doc saved (anonymized or named) |
| `pmm-enablement` | On-demand + quarterly | Sales enablement doc saved + Slack ping |
| `pmm-launch` | On-demand + event-triggered | Launch playbook + Notion tasks + drafts queued |

---

## Orchestrator routing rules

The parent orchestrator (claude-haiku-4-5) routes by trigger:

```
Trigger                              → Skill
─────────────────────────────────────────────────────────────────
07:00 PT M-F cron                    → daily-ideas
Mon/Wed 05:00 PT cron                → founder-content-draft
Nightly 23:00 PT cron                → granola-to-notion
Fri 08:00 PT cron                    → competitive-digest
Event date - 7 days                  → event-followup-orchestrator (prep)
Event date + 1 day                   → event-followup-orchestrator (followup)

Human types "diagnose pipeline"      → pipeline-diagnostic
Human types "decision memo"          → decision-memo-builder
Human types "exec outreach list"     → exec-outreach-list
Human types "pmf check"              → pmf-assessment + 4ps-diagnosis
Human types "battlecard for X"       → pmm-battlecard
```

---

## Skill schema (every skill file follows this)

```markdown
---
name: <skill-name>
trigger: <cron | event | manual>
load-context: <list of company-context files this skill loads>
inputs: <required inputs from Postgres/MCPs/human>
sub-skills: <comma-separated list>
ends-with: <the action this skill MUST take to complete>
model: <haiku | sonnet | opus> + rationale
---

# Skill body

## When to invoke
## Inputs required (with ground-truth source)
## Process
## Hard gates (must pass to ship)
## Output format
## Failure modes + recovery
```

The `ends-with` field is the contract — if the skill returns advice instead of an action, it failed.

---

## Skill detail files

This repo includes detailed specs for the most important skills:

- [daily-ideas.md](daily-ideas.md) — the highest-leverage cron
- [founder-content-draft.md](founder-content-draft.md) — the founder ghostwriting pipeline
- [hallucination-guard.md](hallucination-guard.md) — the most important defensive layer
- [disclosure-gate.md](disclosure-gate.md) — compliance enforcement
- [messaging-rules-check.md](messaging-rules-check.md) — voice rule enforcement
- [decision-memo-builder.md](decision-memo-builder.md) — the proven bundled-memo pattern
- [granola-to-notion.md](granola-to-notion.md) — meeting transcript automation
- [pmf-assessment.md](pmf-assessment.md) — the 5-domain weekly scorecard
- [competitive-digest.md](competitive-digest.md) — Friday competitive intel
- [pmm-positioning.md](pmm-positioning.md) — positioning audits
- [pmm-battlecard.md](pmm-battlecard.md) — named competitor battlecards
- [other-skills.md](other-skills.md) — shorter specs for remaining skills
