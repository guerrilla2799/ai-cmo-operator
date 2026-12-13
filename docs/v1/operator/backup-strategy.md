> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Backup Strategy — Protecting the Moat

The company-context portfolio, CORRECTIONS.md, the scripts library, and the schema are the compounding moat. If any get lost, corrupted, or accidentally overwritten, months of accumulated context disappear.

---

## What needs backup

| Asset | Why it matters | Loss tolerance |
|---|---|---|
| company-context/*.md | Source of truth for everything the AI CMO knows | Zero |
| CORRECTIONS.md | The async correction loop | Zero |
| OPERATOR.md | Agent identity, locked operating rules | Zero |
| skills/*.md | All skill specifications | Low (could re-derive but painful) |
| prompts/*.md | Prompt templates with ground-truth grounding | Low |
| scripts/*.ts | Ad-hoc analysis library | Low (compounds) |
| schema/*.ts | Drizzle schema | Low (could re-derive from Postgres) |
| Your master messaging doc | Locked positioning decisions | Zero |
| Postgres data (metric_snapshots, audit_log, draft, etc.) | Operational data | Low (Supabase backs up) |
| Notion content | Operational data | Low (Notion backs up) |

---

## Backup architecture

Two layers. Both run daily.

### Layer 1: Local git repo with daily auto-commit

The entire ai-cmo-operator folder is a git repo. Cron auto-commits any changes daily at 23:00.

```bash
# crontab entry
0 23 * * * cd "/path/to/your/ai-cmo-operator" && git add -A && git commit -m "auto-backup $(date +%Y-%m-%d)" --allow-empty
```

Branch: `main`. Never force-push, never reset, never `git clean`.

### Layer 2: Private remote repo

Push to a private GitHub repo daily. Off-machine backup.

```bash
# Same cron, with push
0 23 * * * cd "/path/to/your/ai-cmo-operator" && git add -A && git commit -m "auto-backup $(date +%Y-%m-%d)" --allow-empty && git push origin main
```

GitHub encrypts repos at rest. Two-factor required.

### Layer 3 (optional): Cloud sync

If your repo is in a synced folder (iCloud, Dropbox, OneDrive), that's a third layer. Verify the sync includes the repo (not excluded by file size or path).

**Do not rely on cloud sync as the only backup.** It can fail silently. Layers 1 + 2 are the real protection.

---

## What does NOT go in the backup repo

These should never be committed:

- API keys (Anthropic, Notion, Granola, Clay, Slack, Resend, Supabase)
- 1Password vault contents
- Customer-specific NDAs or confidential documents not yet sanitized
- `.env` files
- Personal credentials
- Anything outside the ai-cmo-operator folder

`.gitignore` at the repo root:

```
.env
.env.local
*.key
*.pem
secrets/
node_modules/
.DS_Store
scripts/output/
```

The `scripts/output/` exclusion is important. CSV outputs may contain customer data. Excluding them from git keeps that data local-only.

---

## Restore procedure

If the local folder is lost or corrupted:

1. `cd ~/path/to/parent`
2. `git clone git@github.com:your-org/your-ai-cmo-operator.git ai-cmo-operator`
3. Re-add `.env` from 1Password vault
4. Verify company-context/, CORRECTIONS.md, OPERATOR.md all present and current
5. Resume work where it left off

If the GitHub repo is also lost (account compromised), cloud sync is the last fallback. Otherwise the moat is gone and you rebuild from your master messaging doc + meeting notes + memory.

---

## What to do when you correct a file

1. Edit the file directly.
2. Daily backup picks it up at 23:00.
3. If the change is material (a CORRECTIONS.md addition, new skill, context update), commit immediately rather than waiting:

```bash
cd "/path/to/your/ai-cmo-operator" && git add -A && git commit -m "human: $(echo $1)" && git push
```

Save as a shell alias for easy invocation.

---

## What to do when the AI CMO writes to a file

The AI CMO has write permission to draft files in `draft/`, scripts in `scripts/`, and may eventually update company-context files (with human approval). Every AI write triggers the same git tracking.

For audit purposes, AI-authored commits include `AUTHOR: AI-CMO` in the commit message body:

```
auto-backup 2026-06-15

AI-CMO writes:
- draft/2026-06-15-ceo-thought-leadership-part-2.md (new)
- scripts/output/2026-06-15-disclosure-audit.csv (new, excluded by gitignore)
```

---

## Data retention

| Asset | Retention |
|---|---|
| Git history | Forever. Never delete history. |
| Postgres operational data | 2 years rolling, with quarterly archives to cold storage |
| Old draft rows where status=killed | 1 year retention, then purge from Postgres but keep in git history |
| Resend send logs | 90 days at Resend, then archive to Postgres |
| audit_log | Forever. Never purge. Critical for post-incident review. |

---

## What happens if a backup catches a security issue

If the backup catches sensitive data that shouldn't be there:

1. Stop. Do not push.
2. Remove the sensitive data from the file.
3. Use `git filter-branch` or BFG Repo Cleaner to scrub from history.
4. Force-push (the one time force-push is allowed) to remote.
5. Rotate any compromised credentials.
6. Add a CORRECTIONS.md entry about the near-miss and the fix.

---

## First-time setup checklist

When you set this up (~30 minutes):

- [ ] `cd /path/to/your/ai-cmo-operator/`
- [ ] `git init`
- [ ] Add `.gitignore` per spec above
- [ ] Create your-org/ai-cmo-operator-private repo on GitHub (private, no template, no LICENSE since it's private)
- [ ] `git remote add origin git@github.com:your-org/ai-cmo-operator-private.git`
- [ ] `git add -A && git commit -m "initial commit"`
- [ ] `git push -u origin main`
- [ ] Add the cron job to crontab
- [ ] Test by manually running the cron command and verifying the commit + push succeeded
- [ ] Verify 2FA is enabled on your GitHub account
- [ ] Add this setup to CORRECTIONS.md as completed
