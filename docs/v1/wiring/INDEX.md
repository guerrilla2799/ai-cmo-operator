> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Wiring — How to Attach the Context Portfolio to AI Tools

The `company-context/` folder is a set of 10 markdown files. Files don't do anything until wired into the tools you actually use. Three wiring patterns covered here, in order of recommended adoption.

## 1. System Prompt Patterns (lowest tech, most universal)

Paste relevant context files into system prompts. Works with Claude, ChatGPT, Gemini, anywhere you can set a system prompt. Best for cron jobs that load bounded context.

See [system-prompts.md](system-prompts.md).

## 2. Claude Projects (lowest friction, daily editor work)

Drop the context files into a Claude Project. Every conversation in that project starts with company context loaded. Best for daily editor work where you want the AI CMO loaded by default.

See [claude-projects.md](claude-projects.md).

## 3. MCP Resource Exposure (most powerful, long-term answer)

Expose the `company-context/` folder as an MCP resource. Any MCP-compatible client reads files on demand. The agent pulls what it needs rather than you deciding what to paste.

See [mcp-resource.md](mcp-resource.md).

## Which to Pick

- **First-time setup, daily editor work:** Claude Projects. 10 minutes to set up.
- **Cron jobs (daily ideas, founder content, meeting sync):** System Prompt Patterns. Each cron loads only the 2 to 4 files it needs.
- **Multi-tool access:** MCP Resource. One source of truth, all tools read from it.

Recommended path: Claude Projects + System Prompt Patterns now, MCP Resource when the cron stack is in production.

## What Files to Load For Each Use Case

The key principle from Nathan Whittemore's PCP work: don't load all 10 files for every use case. Irrelevant context dilutes useful context.

| Use case | Files to load |
|---|---|
| General AI CMO editor session | identity, role-and-responsibilities, current-projects, communication-style, preferences-and-constraints |
| Daily ideas cron | identity, current-projects, goals-and-priorities, preferences-and-constraints + today's metric_snapshots block |
| Founder content draft cron | identity, communication-style, domain-knowledge + source corpus |
| Meeting transcript sync cron | identity, current-projects, team-and-relationships, preferences-and-constraints |
| Decision memo builder | identity, current-projects, decision-log, team-and-relationships, goals-and-priorities |
| PMF assessment cron | identity, goals-and-priorities, domain-knowledge, decision-log |
| Competitive digest cron | identity, domain-knowledge, goals-and-priorities |
| Event followup orchestrator | identity, current-projects, team-and-relationships, communication-style |
| Pipeline diagnostic | identity, current-projects, goals-and-priorities, domain-knowledge, decision-log |
| PMM positioning work | identity, domain-knowledge, communication-style, goals-and-priorities |

## Universal Rules

1. **Always include `identity.md`.** It's the file an agent reads if it can only read one. 95% of use cases want this loaded.
2. **Never include `decision-log.md` for content drafting.** It's noise for drafting work.
3. **Always include `communication-style.md` when generating external content.** Voice rules are enforced as code, but the agent should also have the style guide loaded.
4. **Always include `preferences-and-constraints.md` for any external send.** Hard constraints live there.
5. **Refresh stale context.** When a file updates, the system prompt patterns and Claude Project need manual updates. MCP Resource updates automatically.
