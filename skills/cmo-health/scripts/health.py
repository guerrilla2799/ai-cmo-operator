#!/usr/bin/env python3
"""Memory-loop health for the AI CMO workspace. Python 3.9+, standard library only.

Subcommands:
  report       Corrections per week, unpromoted count, stale context files,
               aging NOT SENT items. Exit 0 healthy, 1 flags raised, 2 error.
  unpromoted   Print every correction above the index marker, oldest first.
               With --count, print only the number.
  next-id      Print the next correction ID (C-0001 when the log is empty).

Workspace: --workspace DIR, else $AI_CMO_WORKSPACE, else ./workspace.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

ENTRY = re.compile(r"^##\s+(C-(\d{4,}))\s*[·|]\s*(\d{4}-\d{2}-\d{2})\s*[·|]?\s*(.*)$")
MARKER = re.compile(r"^Promoted through:\s*(C-(\d{4,})|none)\s*$", re.I)
LAST_PROMO = re.compile(r"^Last promotion:\s*(\d{4}-\d{2}-\d{2}|never)\s*$", re.I)
REVIEWED = re.compile(r"^Last reviewed:\s*(\d{4}-\d{2}-\d{2}|never)", re.I | re.M)
STATE_BLOCK = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\b", re.M)
ANY_HEADING = re.compile(r"^##\s", re.M)
CORRECTION_HEADING = re.compile(r"^##\s+C-")
NOT_SENT = re.compile(r"NOT SENT.*?since\s+(\d{4}-\d{2}-\d{2})", re.I)
DATED_OUTPUT = re.compile(r"^(\d{4}-\d{2}-\d{2})-")


def fail(msg):
    print("health: " + msg, file=sys.stderr)
    sys.exit(2)


def valid_date(s):
    try:
        dt.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def workspace_dir(arg):
    ws = arg or os.environ.get("AI_CMO_WORKSPACE") or "workspace"
    if not os.path.isdir(ws):
        fail("no workspace at %s. Run setup first: python3 skills/ai-cmo/scripts/init_workspace.py" % ws)
    return ws


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return None


def parse_date(s, where=""):
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        fail("bad date %s%s" % (s, (" in " + where) if where else ""))


def load_corrections(ws):
    """Return entries as dicts with id, num, date, title, text. Order: ascending ID."""
    text = read(os.path.join(ws, "memory", "CORRECTIONS.md"))
    if text is None:
        fail("missing %s/memory/CORRECTIONS.md" % ws)
    entries, current = [], None
    in_fence = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
        m = None if in_fence else ENTRY.match(line)
        if m:
            parse_date(m.group(3), "CORRECTIONS.md line %d" % n)
            current = {"id": m.group(1), "num": int(m.group(2)), "date": m.group(3),
                       "title": m.group(4).strip(), "lines": [line]}
            entries.append(current)
        elif not in_fence and CORRECTION_HEADING.match(line):
            fail("CORRECTIONS.md line %d isn't a valid entry heading (want '## C-NNNN · YYYY-MM-DD · type'): %s"
                 % (n, line.strip()))
        elif line.startswith("## ") and not in_fence:
            current = None
        elif current is not None:
            current["lines"].append(line)
    seen = {}
    for e in entries:
        if e["num"] in seen:
            fail("duplicate correction ID %s in CORRECTIONS.md" % e["id"])
        seen[e["num"]] = e
        e["text"] = "\n".join(e.pop("lines")).rstrip()
    return sorted(entries, key=lambda e: e["num"])


def load_index(ws):
    text = read(os.path.join(ws, "memory", "CORRECTIONS-INDEX.md"))
    if text is None:
        fail("missing %s/memory/CORRECTIONS-INDEX.md" % ws)
    marker, last = None, None
    for line in text.splitlines():
        m = MARKER.match(line.strip())
        if m:
            marker = 0 if m.group(1).lower() == "none" else int(m.group(2))
        m = LAST_PROMO.match(line.strip())
        if m:
            last = None if m.group(1).lower() == "never" else m.group(1)
            if last:
                parse_date(last, "CORRECTIONS-INDEX.md")
    if marker is None:
        fail("CORRECTIONS-INDEX.md has no 'Promoted through: C-NNNN' line")
    return marker, last


def cmd_unpromoted(ws, count_only):
    entries = load_corrections(ws)
    marker, _ = load_index(ws)
    todo = [e for e in entries if e["num"] > marker]
    if count_only:
        print(len(todo))
        return 0
    if not todo:
        print("Nothing to promote. Promoted through C-%04d." % marker)
        return 0
    print("%d unpromoted correction(s) above C-%04d:\n" % (len(todo), marker))
    for e in todo:
        print(e["text"] + "\n")
    return 0


def cmd_next_id(ws):
    entries = load_corrections(ws)
    marker, _ = load_index(ws)
    top = max([e["num"] for e in entries] + [marker])
    print("C-%04d" % (top + 1))
    return 0


def cmd_report(ws, today, stale_days, as_json):
    entries = load_corrections(ws)
    marker, last_promo = load_index(ws)
    flags = []

    def age(d):
        return (today - parse_date(d)).days

    def newest_block(text):
        """The text of the newest dated block. Ties go to the one nearest the top."""
        heads = list(STATE_BLOCK.finditer(text))
        if not heads:
            return ""
        top = max(heads, key=lambda m: (m.group(1), -m.start()))
        nxt = ANY_HEADING.search(text, top.end())
        return text[top.start():nxt.start() if nxt else len(text)]

    weeks = [0, 0, 0, 0]
    for e in entries:
        a = age(e["date"])
        if 0 <= a < 28:
            weeks[a // 7] += 1
    last14 = weeks[0] + weeks[1]

    unpromoted = [e for e in entries if e["num"] > marker]
    oldest_unpromoted = min((e["date"] for e in unpromoted), default=None)

    state = read(os.path.join(ws, "memory", "STATE.md"))
    if state is None:
        fail("missing %s/memory/STATE.md. Run setup: python3 skills/ai-cmo/scripts/init_workspace.py" % ws)
    archive = read(os.path.join(ws, "memory", "STATE-archive.md")) or ""
    blocks = sorted(STATE_BLOCK.findall(state))
    for b in blocks:
        parse_date(b, "STATE.md")
    archived = STATE_BLOCK.findall(archive)
    for b in archived:
        parse_date(b, "STATE-archive.md")
    newest_state = blocks[-1] if blocks else None
    # Archived blocks count too, or daily wraps would push the first activity out of view.
    first_activity = min(blocks + archived + [e["date"] for e in entries], default=None)

    # Wrap carries open NOT SENT items into each new block, so the newest block is the list.
    not_sent = []
    for line in newest_block(state).splitlines():
        m = NOT_SENT.search(line)
        if m and (today - parse_date(m.group(1), "STATE.md")).days > 7:
            not_sent.append({"item": line.strip("- ").strip(), "since": m.group(1), "days": age(m.group(1))})

    stale = []
    ctx_dir = os.path.join(ws, "company-context")
    if not os.path.isdir(ctx_dir):
        fail("missing %s/company-context/. Run setup: python3 skills/ai-cmo/scripts/init_workspace.py" % ws)
    for name in sorted(os.listdir(ctx_dir)):
        if not name.endswith(".md"):
            continue
        m = REVIEWED.search(read(os.path.join(ctx_dir, name)) or "")
        if not m or m.group(1).lower() == "never":
            stale.append({"file": name, "last_reviewed": "never"})
        elif not valid_date(m.group(1)):
            stale.append({"file": name, "last_reviewed": "unreadable: " + m.group(1)})
        elif age(m.group(1)) > stale_days:
            stale.append({"file": name, "last_reviewed": m.group(1)})

    out_dir = os.path.join(ws, "outputs")
    outputs14 = 0
    if os.path.isdir(out_dir):
        for root, _, files in os.walk(out_dir):
            for f in files:
                m = DATED_OUTPUT.match(f)
                if m and valid_date(m.group(1)) and 0 <= age(m.group(1)) < 14:
                    outputs14 += 1

    if first_activity and age(first_activity) >= 14 and last14 == 0:
        flags.append("LOOP_DEAD: no corrections logged in 14 days. Either nobody is reviewing the "
                     "output or the wrap step is being skipped.")
    if weeks[0] > 10:
        flags.append("HIGH_CORRECTIONS: %d corrections in 7 days. The context files are out of date. "
                     "Promote now." % weeks[0])
    promo_age = age(last_promo) if last_promo else None
    if unpromoted and (len(unpromoted) >= 15
                       or (promo_age is not None and promo_age > 35)
                       or (promo_age is None and age(oldest_unpromoted) > 35)):
        flags.append("PROMOTE_DUE: %d unpromoted correction(s), last promotion %s." %
                     (len(unpromoted), last_promo or "never"))
    if newest_state and age(newest_state) > 7:
        flags.append("STATE_STALE: newest STATE.md block is %d days old." % age(newest_state))
    if stale:
        flags.append("STALE_CONTEXT: %d context file(s) not reviewed in %d days." % (len(stale), stale_days))
    if not_sent:
        flags.append("NOT_SENT_AGING: %d item(s) marked NOT SENT for over 7 days." % len(not_sent))

    result = {
        "workspace": ws, "today": today.isoformat(),
        "corrections_total": len(entries),
        "corrections_by_week": {"0-6d": weeks[0], "7-13d": weeks[1], "14-20d": weeks[2], "21-27d": weeks[3]},
        "promoted_through": "C-%04d" % marker, "last_promotion": last_promo or "never",
        "unpromoted": len(unpromoted), "oldest_unpromoted": oldest_unpromoted,
        "newest_state_block": newest_state, "dated_outputs_last_14d": outputs14,
        "stale_context": stale, "not_sent_aging": not_sent, "flags": flags,
    }
    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print("AI CMO health, %s (workspace: %s)" % (today.isoformat(), ws))
        print("Corrections: %d total. Last 4 weeks, newest first: %s" %
              (len(entries), " / ".join(str(w) for w in weeks)))
        print("Flags fire at no corrections in 14 days or more than 10 in 7 days.")
        print("Promoted through C-%04d, last promotion %s, %d unpromoted." %
              (marker, last_promo or "never", len(unpromoted)))
        print("Newest STATE block: %s. Dated outputs in 14 days: %d." % (newest_state or "none", outputs14))
        for s in stale:
            print("  stale: %s (last reviewed %s)" % (s["file"], s["last_reviewed"]))
        for n in not_sent:
            print("  NOT SENT %d days: %s" % (n["days"], n["item"]))
        print("\n" + ("\n".join("FLAG " + f for f in flags) if flags else "No flags."))
    return 1 if flags else 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="report", choices=["report", "unpromoted", "next-id"])
    ap.add_argument("--workspace")
    ap.add_argument("--today", help="YYYY-MM-DD, for testing")
    ap.add_argument("--stale-days", type=int, default=30)
    ap.add_argument("--count", action="store_true", help="unpromoted: print the number only")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    ws = workspace_dir(a.workspace)
    try:
        today = parse_date(a.today) if a.today else dt.date.today()
    except ValueError:
        fail("--today must be YYYY-MM-DD")
    if a.command == "unpromoted":
        return cmd_unpromoted(ws, a.count)
    if a.command == "next-id":
        return cmd_next_id(ws)
    return cmd_report(ws, today, a.stale_days, a.json)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
