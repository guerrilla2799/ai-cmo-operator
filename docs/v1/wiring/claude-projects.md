> **Design record from June 2026. Not the recommended build. See [CHANGELOG](../../../CHANGELOG.md).**

# Wiring: Company Context in Claude Projects

The simplest wiring. Best for daily editor work where you want the AI CMO loaded by default in conversations.

## Setup (10 minutes)

1. Create a new Claude Project named "AI CMO — [Your Company]" in claude.ai.
2. Add the `company-context/` files to the project's knowledge base.
3. Set project instructions (template below).
4. Every conversation in that project now starts with company context loaded.

## Which Files to Add

For general editor use, add all 10 company-context files. The project handles them well within the knowledge base size limit.

For more targeted projects, see the alternatives below.

## Project Instructions Template

```
You have access to the company context portfolio in the project knowledge base.
This is the operating context for AI CMO work for [Your Company].

Use the context to inform your responses. Don't reference it explicitly unless
asked. Just know the company.

Specific behaviors:

- For any external content draft, run through the locked voice rules in
  communication-style.md and the constraints in preferences-and-constraints.md.

- For any compliance-sensitive mention (investors, customers, partners), classify
  as factual mention vs. endorsement-shaped. Endorsement-shaped without disclosure
  language is a hard block.

- For pipeline diagnosis, name the binding 4 P (Persona / Problem / Promise /
  Product) before recommending tactics.

- Stage discipline: PMF Level [your level]. Per goals-and-priorities.md, never
  recommend tactics that violate stage discipline.

- When I correct an output, the correction is a candidate for CORRECTIONS.md.
  Note that explicitly so I can decide whether to append it to the file.

- When I ask for something concrete (an analysis, a draft, a list), end with
  the artifact. Don't end on advice or summary.
```

## Alternative Project Configurations

You can create multiple Claude Projects for different work modes.

### "AI CMO — Strategy"

Files: identity.md, goals-and-priorities.md, current-projects.md, decision-log.md, domain-knowledge.md
Instructions: Focus on strategic decisions, pipeline diagnosis, positioning calls.

### "AI CMO — Content"

Files: identity.md, communication-style.md, domain-knowledge.md, team-and-relationships.md, preferences-and-constraints.md
Instructions: Drafting and reviewing content. Voice rules and disclosure gates always apply.

### "AI CMO — Operations"

Files: identity.md, role-and-responsibilities.md, current-projects.md, team-and-relationships.md, tools-and-systems.md
Instructions: Operations, event coordination, Notion task management, meeting review.

## Tips

1. **Update files in the project when source files update.** Claude Projects are static uploads. Stale context is worse than no context.
2. **Use the chat in the project, not Claude.ai's general chat.** The point is the loaded context.
3. **For "ask the AI CMO" lookups,** keep one project with all 10 files loaded.

## Limitations vs. MCP Resource

- Files are static uploads. For automatic updates when context files change, use MCP Resource.
- Each Claude Project is separate. If you have three projects, you maintain three copies of each file.
- Works only with Claude.ai. For editor sessions in Claude Code, MCP Resource works better.
