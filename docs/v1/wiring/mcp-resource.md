> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Wiring: Company Context as MCP Resource

The most powerful wiring option and the long-term answer. Exposes the `company-context/` folder via MCP so any compatible client (Claude Code editor, Claude Desktop, Claude Agent SDK crons) reads files on demand. No copy-paste.

## What This Does

The `company-context/` folder lives in your repo. An MCP server exposes that folder as a resource. Any MCP-compatible AI tool can list and read files in the folder.

The agent pulls only what it needs for the current task, not what you pre-decide. Better than pasting because the agent can request a different file mid-conversation if it realizes the loaded context isn't enough.

## Setup — Local Filesystem MCP

The fastest path.

### Step 1: Verify folder exists

```bash
ls /path/to/your/ai-cmo-operator/company-context/
```

10 markdown files should be present.

### Step 2: Add the MCP filesystem server to Claude Code config

Edit `~/.claude/settings.json` to add (or extend) the `mcpServers` section:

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

Restart Claude Code. The MCP should appear in `claude mcp list`.

### Step 3: Test

Open a Claude Code session and ask:

> "List the files in company-context and read identity.md."

If the agent returns the file list and the contents, the MCP is working.

## Setup — Cron Jobs (Claude Agent SDK)

The Agent SDK loads MCPs differently than the Claude Code editor. Headless `claude -p` does NOT work for this.

### TypeScript pattern

```typescript
import { ClaudeAgent, ClaudeAgentOptions } from "@anthropic-ai/claude-agent-sdk";

const CONTEXT_PATH = "/path/to/your/ai-cmo-operator/company-context";

const options: ClaudeAgentOptions = {
  model: "claude-haiku-4-5",
  system_prompt: "[skill body]",
  mcp_servers: {
    "company-context": {
      command: "npx",
      args: [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        CONTEXT_PATH,
      ],
    },
    // ... other MCPs (Granola, Notion, Google Workspace)
  },
  allowed_tools: [
    "mcp__company-context__*",
    // ... other allowed tools
  ],
  permission_mode: "bypassPermissions",
  max_turns: 50,
};

const agent = new ClaudeAgent(options);

await agent.run(`
  Run the daily ideas skill.

  Load the necessary company-context files (identity, current-projects,
  goals-and-priorities, preferences-and-constraints). Use today's
  metric_snapshots values from the prompt block below. Generate 3 to 5 ideas.
  End by sending the email via Resend.

  [ground truth + corrections + metric block]
`);
```

The skill itself decides which files to load via the MCP. The cron doesn't pre-decide.

## Tips

1. **Start with local filesystem.** Move to remote MCP server only if you need multi-device access.
2. **Update files in place.** No redeployment needed. The MCP resource updates automatically when files change.
3. **Don't expose sensitive files.** The company-context folder is visible to any agent the AI CMO uses. Don't put customer NDAs, financial details, or secrets in there.
4. **Consider access control if serving remotely.** If you ever expose the company-context folder from a cloud server, add auth.

## What This Unlocks

Once company-context is an MCP resource, every agent the AI CMO builds reads from the same source of truth.

- Daily ideas cron reads identity + current-projects + goals + preferences.
- Founder content draft reads identity + communication-style + domain-knowledge.
- Meeting sync reads team-and-relationships + current-projects + preferences.
- Editor session has access to all 10.
- Future Claude Desktop sessions have access to all 10.
- Future hire's tools (if any wire to MCP) have access to all 10.

One folder. One source of truth. Universal access.

## What This Replaces

Once MCP Resource is wired, the Claude Projects approach and most of the system prompt patterns become redundant for the cron stack. Keep them for fallback (when MCP is unavailable) or for tools that don't support MCP.

Recommended path: system prompt patterns for production crons (predictable, bounded, debuggable). MCP Resource for the editor layer (daily work).
