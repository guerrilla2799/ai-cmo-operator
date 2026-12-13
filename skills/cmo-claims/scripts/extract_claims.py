#!/usr/bin/env python3
"""Pull every checkable claim out of a draft and match it to the claims register.
Python 3.9+, standard library only.

Usage:
  extract_claims.py DRAFT [--register PATH] [--internal] [--json]

Finds money, percentages, multiples, counts ("140 customers"), quoted text, and any
customer or person named in the register. Each one gets a status:

  cleared             in the register and cleared for this audience
  sourced-not-cleared in the register, but cleared only internally, or not at all
  altered-quote       a quote that is close to a registered quote but not identical
  no-source           not in the register
  note                a date or period, listed for a human to check, never blocking

A quote is any quoted text of two or more words, including a quote that wraps onto the
next line. Money matches a register figure in the same currency within 2%, so $2,410,000
matches $2.4M and $2.5M doesn't. A register row clears a claim only when its Cleared cell
is exactly external (or internal, with --internal) and its Source cell is filled in.

Default audience is external. --internal accepts rows cleared for internal use.
A leading minus sign counts, so -31% never clears a registered 31%. An exact quote must
match the registered wording character for character apart from quote marks and spacing.
A change of case or wording makes it an altered quote.

Exit 0 when every blocking claim is cleared, 1 when any is not, 2 on a usage error or a
missing register file.
"""
import argparse
import difflib
import json
import os
import re
import sys

NOUNS = (r"customers?|clients?|logos?|accounts?|users?|companies|teams?|deals?|opportunities|"
         r"meetings?|leads?|employees|people|partners?|markets?|countries|integrations?|"
         r"days?|weeks?|months?|years?|hours?|reps?|seats?|locations?|stores?|sites?")
SCALE = {"k": 1e3, "thousand": 1e3, "m": 1e6, "mm": 1e6, "million": 1e6, "b": 1e9, "billion": 1e9}

PATTERNS = [
    ("money", re.compile(r"(?<![\w.])[-−]?[$€£]\s?\d[\d,]*(?:\.\d+)?(?:\s?(?:mm|k|m|b|thousand|million|billion))?(?![\w])", re.I)),
    ("percent", re.compile(r"(?<![\w.])[-−]?\d+(?:\.\d+)?\s?(?:%|percent\b)", re.I)),
    ("multiple", re.compile(r"(?<![\w.])[-−]?\d+(?:\.\d+)?x\b", re.I)),
    ("count", re.compile(r"\b\d[\d,]*(?:\.\d+)?(?:\s?(?:k|thousand|mm|m|million|b|billion))?\+?\s+(?:"
                         + NOUNS + r")\b", re.I)),
    ("date", re.compile(r"\b(?:Q[1-4]|H[12])(?:\s?(?:20\d\d|FY\d\d))?\b|\b20\d\d\b")),
]
# Quoted text may wrap onto the next line but never crosses a blank line.
QUOTE = re.compile(r"[\"“]((?:[^\"“”\n]|\n(?![ \t]*\n))+?)[\"”]")
CLEARANCES = ("external", "internal", "no")
NO_SOURCE = ("", "-", "—", "n/a", "none", "tbd")
MONEY_TOLERANCE = 0.02
BLOCKING = {"money", "percent", "multiple", "count", "quote", "name"}


def fail(msg):
    print("extract_claims: " + msg, file=sys.stderr)
    sys.exit(2)


def norm_number(kind, text):
    t = text.lower().replace(",", "").replace("−", "-").strip()
    sign = -1 if t.startswith("-") else 1
    t = t.lstrip("-").strip()
    if kind == "money":
        m = re.search(r"(\d+(?:\.\d+)?)\s?(mm|k|m|b|thousand|million|billion)?", t)
        return (t[0], sign * round(float(m.group(1)) * SCALE.get(m.group(2) or "", 1), 2))
    if kind in ("percent", "multiple"):
        return sign * float(re.search(r"\d+(?:\.\d+)?", t).group(0))
    if kind == "count":
        m = re.search(r"(\d+(?:\.\d+)?)(?:\s?(k|thousand|mm|m|million|b|billion))?\+?\s+(\w+)", t)
        return (float(m.group(1)) * SCALE.get(m.group(2) or "", 1), m.group(3).rstrip("s"))
    return t


def norm_text(s, fold=True):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"\s+", " ", s).strip().strip('"').strip()
    return s.lower() if fold else s


def read_register(path):
    """Parse the markdown table rows: ID | Type | Claim | Value | Source | Cleared | As of."""
    rows = []
    if not path or not os.path.exists(path):
        return rows
    in_fence = False
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or not line.startswith("|") or re.match(r"^\|\s*:?-+", line):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 6 or cells[0].lower() == "id" or not cells[0]:
                continue
            rows.append({"id": cells[0], "type": cells[1].lower(), "claim": cells[2],
                         "value": cells[3], "source": cells[4], "cleared": cells[5].lower()})
    return rows


def clearance_problem(row):
    """Why a register row can't clear anything, or None when it can."""
    if row["cleared"] not in CLEARANCES:
        return "register says cleared: %s, which isn't external, internal, or no" % (row["cleared"] or "(blank)")
    if row["source"].strip().lower() in NO_SOURCE:
        return "register row has no source"
    return None


def cleared_for(row, internal):
    if clearance_problem(row):
        return False
    return row["cleared"] == "external" or (internal and row["cleared"] == "internal")


def why_not(row):
    return clearance_problem(row) or "register says cleared: " + row["cleared"]


def register_numbers(rows):
    out = []
    for r in rows:
        if r["type"] not in ("number", "metric", "stat"):
            continue
        for kind, pat in PATTERNS:
            if kind == "date":
                continue
            for m in pat.finditer(r["value"]):
                out.append((kind, norm_number(kind, m.group(0)), r))
    return out


def number_match(kind, a, b):
    if kind == "money":
        if a[0] != b[0]:
            return False
        if b[1] == 0:
            return a[1] == 0
        return abs(a[1] - b[1]) / abs(b[1]) <= MONEY_TOLERANCE
    if kind == "count":
        return a[0] == b[0] and (a[1] == b[1] or a[1][:4] == b[1][:4])
    return a == b


def blank(match):
    return re.sub(r"[^\n]", " ", match.group(0))


def scan(text, rows, internal):
    if text.startswith("---\n"):
        text = re.sub(r"\A---\n.*?\n---\n", blank, text, flags=re.S)
    text = re.sub(r"^```.*?^```", blank, text, flags=re.M | re.S)
    reg_nums = register_numbers(rows)
    quotes = [r for r in rows if r["type"] == "quote"]
    names = [r for r in rows if r["type"] in ("customer", "person", "partner", "name") and r["value"]]
    found = []

    def add(line_no, kind, span, status, row=None, detail=""):
        found.append({"line": line_no, "kind": kind, "text": span, "status": status,
                      "register": row["id"] if row else "", "detail": detail})

    for n, line in enumerate(text.splitlines(), 1):
        taken = []
        for kind, pat in PATTERNS:
            for m in pat.finditer(line):
                if any(s <= m.start() < e for s, e in taken):
                    continue
                taken.append((m.start(), m.end()))
                span = m.group(0).strip()
                if kind == "date":
                    add(n, kind, span, "note")
                    continue
                val = norm_number(kind, span)
                hit = next((r for k, v, r in reg_nums if k == kind and number_match(kind, val, v)), None)
                if hit is None:
                    add(n, kind, span, "no-source")
                elif cleared_for(hit, internal):
                    add(n, kind, span, "cleared", hit)
                else:
                    add(n, kind, span, "sourced-not-cleared", hit, why_not(hit))
        for r in names:
            if re.search(r"(?<![\w])" + re.escape(r["value"]) + r"(?![\w])", line, re.I):
                status = "cleared" if cleared_for(r, internal) else "sourced-not-cleared"
                add(n, "name", r["value"], status, r, "" if status == "cleared" else why_not(r))
    for m in QUOTE.finditer(text):
        q = re.sub(r"\s+", " ", m.group(1)).strip()
        if len(q.split()) < 2:
            continue
        n = text.count("\n", 0, m.start()) + 1
        nq = norm_text(q)
        exact = next((r for r in quotes if norm_text(r["value"], fold=False) == norm_text(q, fold=False)), None)
        if exact:
            status = "cleared" if cleared_for(exact, internal) else "sourced-not-cleared"
            add(n, "quote", q, status, exact, "" if status == "cleared" else why_not(exact))
            continue
        close = max(quotes, key=lambda r: difflib.SequenceMatcher(None, norm_text(r["value"]), nq).ratio(),
                    default=None)
        ratio = difflib.SequenceMatcher(None, norm_text(close["value"]), nq).ratio() if close else 0
        if close and ratio >= 0.6:
            add(n, "quote", q, "altered-quote", close, "registered wording: " + close["value"])
        else:
            add(n, "quote", q, "no-source")
    found.sort(key=lambda f: f["line"])
    return found


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft")
    ap.add_argument("--register")
    ap.add_argument("--internal", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    ws = os.environ.get("AI_CMO_WORKSPACE") or "workspace"
    register = a.register or os.path.join(ws, "ground-truth", "claims-register.md")
    try:
        with open(a.draft, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        fail("draft not found: %s" % a.draft)
    if not os.path.isfile(register):
        fail("no claims register at %s. Setup creates it, or pass --register PATH." % register)
    rows = read_register(register)
    found = scan(text, rows, a.internal)
    blocking = [f for f in found if f["kind"] in BLOCKING and f["status"] != "cleared"]
    if a.json:
        print(json.dumps({"draft": a.draft, "register": register, "register_rows": len(rows),
                          "audience": "internal" if a.internal else "external",
                          "claims": found, "blocking": len(blocking)}, indent=2))
    else:
        if not rows:
            print("warning: no register rows read from %s, so nothing can clear" % register)
        for f in found:
            print("line %d  %-8s %-20s %s%s%s" % (
                f["line"], f["kind"], f["status"], f["text"],
                ("  [" + f["register"] + "]") if f["register"] else "",
                ("  " + f["detail"]) if f["detail"] else ""))
        print("\n%d claim(s) found, %d blocking for %s use." %
              (len(found), len(blocking), "internal" if a.internal else "external"))
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
