# Field notes, June to December 2026

I published v1 in June as a design. Then I ran versions of it with three companies for six months, and these notes cover what happened. I've left out company names, industries, and anything else that would identify them.

## The scheduled stack never ran

v1's headline was seven scheduled jobs, a Postgres database, a React dashboard, and a 7am email, for $60 to $80 a month. In July I audited the first install. Apart from the entries seeded at setup, its correction log hadn't grown in its first month, it had never created its output folder, and the 7am email had never gone out.

The second company never built the stack at all, and by the third I didn't propose it.

Every scheduled job needed credentials, a server, and someone reading the logs, and every week there was marketing work that mattered more than finishing that setup.

## The modes barely ran either

v1 described about twenty skills, each meant to run as its own mode (daily ideas, a competitive digest, a decision memo, and so on). Through December 12 the three companies had two output files between them from six months of work, one daily brief and one status digest.

I'd assumed that even without a schedule, people would call the modes by hand. I barely did, and I wrote them.

## The memory ran

After the July audit I put correction logging into the end-of-session wrap. I'd finish a working session and the agent would write down where things stood, plus every correction I'd given it. When I counted on December 13, the three companies' logs held 429 corrections (264, 88, and 77).

Most corrections were small, things like "use the March number, not February's," "say customers, not clients," and "the CFO approves anything about pricing." Once logged, each one became a rule the next working session read at the start, along with the context files.

v1 set a target of 2 to 5 corrections a week. Below that, either nobody's reading the output or nobody's bothering to log what they changed. One company's log averaged about four a week. The busiest averaged about ten, with several weeks well past that. In v2 the `cmo-health` script reports the weekly count first and raises a flag at more than ten in seven days, because a week like that usually means a context file is wrong and needs a rewrite.

## What broke

Entries went into the correction log, and nothing ever sorted them or wrote them into the files the modes loaded. When I inspected the biggest log in December, none of its entries had made it into those files. The corrections helped the working sessions that read the log, the modes never saw them, and the log took longer to read every week.

The project list and the session log both held status at two of the companies, and at both the project list was stale within a month.

"Never auto-sends" was a line in a markdown file, and nothing stopped a send tool from running. The checks on numbers and voice ran in the same session the draft was written in, which is like asking a writer to proofread their own copy a minute after finishing it.

The stage framework assumed venture funding. One of the three companies wasn't on a venture path, and I kept getting recommendations built around a next round that company had no plans to raise.

## What v2 does about each

| Finding | v2 |
|---|---|
| Scheduled jobs didn't run | Runs happen in your session when you ask. Scheduling the brief is optional, for after two weeks of daily use ([scheduling.md](scheduling.md)). |
| Modes barely ran | Seven core skills built around the brief and the memory. Four of the other modes come back as opt-in extras ([extending.md](extending.md)). |
| The log only grew | Corrections get IDs. `cmo-promote` writes them into the context files monthly, or whenever `cmo-health` raises PROMOTE_DUE, and each run loads only the ones not yet promoted. |
| Status in two places | `STATE.md` holds status. `current-projects.md` is a list. |
| Safety rules were lines in a markdown file | Scripts with exit codes, `ask` rules on send tools, and a judge subagent with a fresh context. [architecture.md](architecture.md) lists what each one can't catch. |
| Venture assumption | Setup asks for the funding path (venture, profitable, or bootstrapped), and the brief reads the matching guidance. |

## If you're starting now

Run the brief and the wrap by hand for two weeks before you add anything, and run `cmo-health` once a week. Look at the corrections count first.
