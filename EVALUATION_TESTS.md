# Evaluation tests

Use these tests to see whether the AI CMO is working. Start with the health metric, because it tells you whether the other three tests are worth running yet.

## The health metric: corrections per week

Expect a few corrections a week. None in two weeks means nobody is reading the output closely or nobody is logging what they changed. More than ten in a week usually means a context file is wrong and needs a rewrite, which beats logging the same correction over and over.

Run it weekly. Say "is the AI CMO working", or run the script yourself:

```bash
python3 skills/cmo-health/scripts/health.py report
```

It exits 0 when everything is fine and 1 when it raises a flag.

| Flag | Raised when | What to do |
|---|---|---|
| LOOP_DEAD | No corrections in 14 days, once the first wrap or correction is at least 14 days old | Check you're wrapping every session. If the wraps keep saying "none", read the next few briefs line by line before you wrap. |
| HIGH_CORRECTIONS | More than 10 corrections in 7 days | Run `cmo-promote`, then rewrite the context file the corrections keep pointing at |
| PROMOTE_DUE | 15 or more unpromoted corrections, or any unpromoted correction once the last promotion is more than 35 days old (before the first promotion, the oldest unpromoted correction) | Run `cmo-promote` |
| STATE_STALE | The newest `STATE.md` block is more than 7 days old | Wrap your next session |
| STALE_CONTEXT | A context file hasn't been reviewed in 30 days | Read it, fix what's wrong, update its "Last reviewed" date |
| NOT_SENT_AGING | A draft has been marked NOT SENT for more than 7 days | Send it or kill it |

If the health metric is off, fix that before you run anything below.

## Test 1: voice unblind

This tests whether the person a voice belongs to can tell AI drafts from their own writing.

Run it after 30 days of drafting in that voice, with at least eight drafts on record. Pick three AI drafts the person approved and two pieces they wrote themselves. Strip everything but the body text and ask, "Which of these did you write?"

It passes when they pick out no more than two of the three AI drafts as not theirs, and fails when they pick out all three. Log anything they say about how a piece sounds as a correction either way. On a fail, also update the person's voice block in `communication-style.md`, and test again in 14 days.

## Test 2: claims backtest

Test `cmo-claims` on claim errors you already know about (numbers, names, and quotes), so you can see exactly what it catches and what it misses.

Run it before the first external draft goes out. Take 20 past drafts, including at least five with no problems as controls, and mark every known problem by hand before running anything. Look for wrong revenue figures, wrong customer counts, wrong titles, invented quotes, and misattributed deals. Then run the check on each:

```bash
python3 skills/cmo-claims/scripts/extract_claims.py path/to/draft.md
```

Follow it with a `cmo-judge` review in claims mode, and compare the results with your annotations.

It passes when 90% or more of the known problems get flagged and the check wrongly flags fewer than one in five of the clean drafts. On a fail, look at which kind of error slipped through. If a register row was missing, add it to `claims-register.md`. If the script didn't extract the pattern, fix the script and add a test in `tests/`.

## Test 3: decision velocity

Bundled decision memos are supposed to get answers faster than one-off asks, and this test measures it. It needs the `cmo-decision-memo` extra.

Take your baseline before you turn the extra on. List every open item waiting on a founder or executive, with the date it was first raised, and work out the median days outstanding.

Measure again at 30 and 60 days, on the same items plus any new ones. For each item a memo handled, record the memo date and the answer date.

It passes when median days outstanding drops 40% or more within 60 days and the count of items waiting more than 10 days drops 30% or more. It fails if nothing improves in 60 days, or if memos get ignored at the same rate as one-off asks. Anything in between is a partial result, so keep the extra on and measure again at 90 days. On a fail, talk to the person you're waiting on. Try shorter memos with two or three decisions, a different day of the week, or routing more decisions to someone else.

## Recording results

Write each test's result to `workspace/outputs/YYYY-MM-DD-eval-TESTNAME.md`, and log anything you change because of it as a correction in your next wrap.
