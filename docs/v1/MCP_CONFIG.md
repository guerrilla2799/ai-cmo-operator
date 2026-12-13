> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../CHANGELOG.md).**

# MCP_CONFIG — MCP Servers + Integration Playbook

Which MCPs the AI CMO uses, how to wire them via Claude Agent SDK (NOT `claude -p`), and which to skip.

Critical: headless `claude -p` does NOT load MCP servers. For cron jobs that need MCPs (Granola, Notion, Google Workspace, Clay, company-context filesystem), use Claude Agent SDK (Python or TypeScript).

---

## Architecture

```
                ┌─────────────────────────────────────────┐
                │   Human (editor — Claude Code)          │
                │   loads MCPs directly via claude config │
                └────────────┬────────────────────────────┘
                             │
                  ┌──────────┴───────────┐
                  │   The Cron Layer     │
                  │   Claude Agent SDK   │
                  │   ClaudeAgentOptions │
                  │     mcp_servers={…}  │
                  │     allowed_tools=[…]│
                  │     permission_mode= │
                  │      "bypassPermissions"│
                  └──────────┬───────────┘
                             │
        ┌────────────────────┴─────────────────────────────┐
        │            │           │           │             │
   ┌────▼─────┐ ┌────▼─────┐ ┌────▼─────┐ ┌────▼──────┐ ┌─▼──────┐
   │ company- │ │  Notion  │ │  Granola │ │  Google   │ │  Clay  │
   │ context  │ │   MCP    │ │   MCP    │ │ Workspace │ │  MCP   │
   │ FS MCP   │ │          │ │ (Pantry  │ │   MCP     │ │ or API │
   │          │ │          │ │  fallback│ │           │ │        │
   └──────────┘ └──────────┘ └──────────┘ └───────────┘ └────────┘
```

---

## MCPs the AI CMO Actively Uses

### Tier A: cron jobs (must work via Agent SDK)

| MCP | Purpose | Used by |
|---|---|---|
| company-context filesystem MCP | Load 10 context files selectively | Every cron + every editor session |
| Granola MCP | Pull meeting transcripts nightly | granola-to-notion |
| Notion MCP | Create + update Content Intake DB tasks | granola-to-notion, daily-ideas, content-intake-router |
| Google Workspace MCP | Read founder Gmail, read Calendar, create drafts | daily-ideas, founder-content-draft, event-followup-orchestrator |
| Pantry MCP | Granola fallback | granola-to-notion |
| Clay MCP (when available) | Account enrichment, intent signals, ICP scoring, list builds | exec-outreach-list, pmm-positioning, content-intake-router |

### Tier B: editor use

| MCP | Purpose |
|---|---|
| Gmail MCP | Granular Gmail operations |
| Google Calendar MCP | Calendar management |
| Google Drive MCP | Reading strategic docs |
| Fathom MCP | Alternative meeting source |
| Stitch MCP | Design system imports |

### Tier C: not used

| MCP | Reason |
|---|---|
| HubSpot MCP | Available if you use HubSpot, but most stacks have direct API access |
| Canva MCP | Brand assets typically live in Figma |

---

## company-context Filesystem MCP Setup

The most-loaded MCP. Exposes the company-context folder so every skill can read context on demand.

### Step 1: Verify folder

```bash
ls /path/to/your/ai-cmo-operator/company-context/
```

10 markdown files should be present.

### Step 2: Add to `~/.claude/settings.json`

```json
{
  "mcpServers": {
    "company-context": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/path/to/your/ai-cmo-operator/company-context"
      ]
    }
  }
}
```

### Step 3: Restart Claude Code

The MCP appears in `claude mcp list`. Test by asking Claude to read identity.md.

### Step 4: Wire for cron via Agent SDK

```typescript
import { ClaudeAgent, ClaudeAgentOptions } from "@anthropic-ai/claude-agent-sdk";

const CONTEXT_PATH = "/path/to/your/ai-cmo-operator/company-context";

const options: ClaudeAgentOptions = {
  model: "claude-haiku-4-5",
  mcp_servers: {
    "company-context": {
      command: "npx",
      args: ["-y", "@modelcontextprotocol/server-filesystem", CONTEXT_PATH],
    },
    // ... other MCPs (Granola, Notion, Google Workspace)
  },
  allowed_tools: [
    "mcp__company-context__*",
    "mcp__notion__*",
    "mcp__granola__*",
  ],
  permission_mode: "bypassPermissions",
};
```

---

## Cron wiring pattern (Granola sync example)

```typescript
// cron/granola-notion-sync.ts
import { ClaudeAgent, ClaudeAgentOptions } from "@anthropic-ai/claude-agent-sdk";
import { readFileSync } from "fs";

const skillBody = readFileSync("./skills/granola-to-notion.md", "utf-8");

const options: ClaudeAgentOptions = {
  model: "claude-opus-4-7-[1m]",
  system_prompt: `You are running the granola-to-notion skill.\n\nSkill body:\n${skillBody}\n\nLoad necessary company-context files via the company-context MCP.`,
  mcp_servers: {
    "company-context": {
      command: "npx",
      args: ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/your/ai-cmo-operator/company-context"],
    },
    granola: {
      command: "npx",
      args: ["-y", "@claude-ai/granola-mcp"],
      env: { GRANOLA_API_KEY: process.env.GRANOLA_API_KEY! },
    },
    notion: {
      command: "npx",
      args: ["-y", "@claude-ai/notion-mcp"],
      env: { NOTION_API_KEY: process.env.NOTION_API_KEY! },
    },
  },
  allowed_tools: ["mcp__company-context__*", "mcp__granola__*", "mcp__notion__*"],
  permission_mode: "bypassPermissions",
  max_turns: 50,
};

const agent = new ClaudeAgent(options);
await agent.run(`Run the granola-to-notion skill for tonight's sync. ...`);
```

Schedule via Supabase cron or Netlify Scheduled Functions.

---

## Preflight MCP validation

Don't trust `claude mcp list`. Validate by running a known-good MCP call before scheduling cron.

```typescript
async function validateMcpAccess() {
  const checks = [
    { name: "company-context", test: async () => await callMcpTool("company-context", "read_file", { path: "identity.md" }) },
    { name: "granola", test: async () => await callMcpTool("granola", "list_meetings", { limit: 1 }) },
    { name: "notion", test: async () => await callMcpTool("notion", "notion-search", { query: "Content Intake" }) },
    { name: "google_workspace", test: async () => await callMcpTool("google_workspace", "list_gmail_labels", {}) },
  ];

  for (const check of checks) {
    try {
      await check.test();
      console.log(`✅ MCP ${check.name} working`);
    } catch (e) {
      console.error(`❌ MCP ${check.name} failed:`, e);
      await postSlack(`Preflight failed: ${check.name}`);
    }
  }
}
```

---

## Resend Configuration

- **Verified domain:** your-company.com (verify day 1)
- **From addresses:**
  - `cmo@your-company.com` (AI CMO ops, daily ideas to VP, internal summaries)
  - `ceo@your-company.com` (CEO Gmail, via Google Workspace MCP draft creation)
  - `cto@your-company.com` (CTO Gmail, via Google Workspace MCP draft creation)
- **Cold outbound (warmed alternates):** 2 to 3 alternate domains. Register, configure SPF/DKIM/DMARC, 8-week warmup, monitor inbox placement.

---

## Cost Monitoring

See `operator/cost-control.md` for full details. Estimated monthly:

- Daily ideas (M-F): ~$5 Haiku
- Slack summary: ~$1 Haiku
- Founder content (Mon + Wed): ~$15 Opus
- Granola sync (nightly): ~$20 Opus
- Competitive digest (Fri): ~$5 Sonnet
- PMF assessment (Sun): ~$5 Sonnet
- PMM skills (on-demand): ~$10-20 Opus

**Total estimated: $60 to $80/mo LLM** (SaaStr's 10K runs ~$80/mo for comparison)

---

## Failover

| MCP | If down |
|---|---|
| company-context filesystem MCP | Fall back to direct filesystem read. Local, MCP is convenience. |
| Granola | Try Pantry MCP. If both fail, queue retry, Slack-ping. |
| Notion | Write to queue. Drain when back. |
| Gmail/Calendar | Degrade dashboard, don't block daily ideas. |
| Resend | Queue drafts, alert. Never lose a draft. |
| Clay | Fall back to manual list builds. Surface to human. |

---

## Day-1 Setup Checklist

1. Verify Resend domain (1 hour, 24h DNS propagation)
2. Register 2 to 3 alternate sending domains (30 min)
3. Generate Notion integration token (15 min)
4. Generate Granola API key (5 min)
5. Generate Slack webhook for #ai-cmo (10 min)
6. Generate Clay API key (5 min)
7. Set up Supabase project with schema (1 hour)
8. Configure env vars in Netlify + Supabase Edge Functions (30 min)
9. Add company-context filesystem MCP to `~/.claude/settings.json` (5 min)
10. Run preflight check against all MCPs (15 min)
11. Deploy Week 1 crons (1 day)

Total Day-1 setup: ~6 hours before the system writes its first daily ideas email.
