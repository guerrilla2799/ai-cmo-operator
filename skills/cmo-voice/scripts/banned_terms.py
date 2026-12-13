#!/usr/bin/env python3
"""Find banned terms and banned punctuation in a draft. Python 3.9+, standard library only.

Usage:
  banned_terms.py DRAFT [--style PATH] [--extra TERM ...] [--json]

The list comes from the fenced block marked `banned-terms` in
workspace/company-context/communication-style.md, one term or phrase per line.
Two switches are allowed inside that block: !em-dash and !semicolon.

Fenced code (backtick or tilde fences, indented up to three spaces), inline code of any
backtick length, and YAML frontmatter in the draft are skipped.
Exit 0 clean, 1 at least one hit, 2 usage error or no banned-terms block.
"""
import argparse
import bisect
import json
import os
import re
import sys

BLOCK = re.compile(r"^```banned-terms\s*\n(.*?)^```", re.M | re.S)
FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
FENCE_CLOSE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*$")
# A run of n backticks opens inline code, and the next run of exactly n closes it. A span
# may wrap onto the next line but never crosses a blank line.
INLINE = re.compile(r"(?<!`)(`+)(?!`)((?:[^\n]|\n(?![ \t]*\n))+?)(?<!`)\1(?!`)")
# Between words of a phrase: spaces, or one line wrap. Never a blank line.
GAP_RE = r"(?:[ \t]+|[ \t]*\n[ \t]*)"


def fail(msg):
    print("banned_terms: " + msg, file=sys.stderr)
    sys.exit(2)


def load_terms(style_path, extra):
    try:
        with open(style_path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        fail("style file not found: %s" % style_path)
    m = BLOCK.search(text)
    if not m:
        fail("no ```banned-terms block in %s" % style_path)
    terms, switches = [], set()
    for raw in m.group(1).splitlines() + list(extra or []):
        t = raw.strip()
        if not t or t.startswith("#"):
            continue
        if t.startswith("!"):
            switches.add(t[1:].lower())
        else:
            terms.append(t)
    return terms, switches


def blank(match):
    return re.sub(r"[^\n]", " ", match.group(0))


def scannable(text):
    if text.startswith("---\n"):
        text = re.sub(r"\A---\n.*?\n---\n", blank, text, flags=re.S)
    out, fence = [], None
    for line in text.split("\n"):
        if fence is None:
            m = FENCE_OPEN.match(line)
            if m:
                fence = m.group(1)
                out.append(" " * len(line))
            else:
                out.append(line)
            continue
        out.append(" " * len(line))
        m = FENCE_CLOSE.match(line)
        if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
            fence = None
    return INLINE.sub(blank, "\n".join(out))


def term_pattern(term):
    body = GAP_RE.join(re.escape(w) for w in term.split())
    # Not inside a word, and not the tail of a contraction like "they're", but a term
    # inside quote marks ('leverage') still counts.
    left = r"(?<!\w)(?<!\w')" if term[0].isalnum() else ""
    right = r"(?![\w])" if term[-1].isalnum() else ""
    return re.compile(left + body + right, re.I)


def scan(text, terms, switches):
    """Scan the whole masked text, so a phrase split by a line wrap still counts."""
    body = scannable(text)
    starts = [0] + [m.end() for m in re.finditer("\n", body)]

    def where(offset):
        n = bisect.bisect_right(starts, offset)
        return n, offset - starts[n - 1] + 1

    found = []
    for term in terms:
        for m in term_pattern(term).finditer(body):
            found.append((m.start(), term, re.sub(r"\s+", " ", m.group(0))))
    if "em-dash" in switches:
        for m in re.finditer("—| -- ", body):
            found.append((m.start(), "!em-dash", m.group(0)))
    if "semicolon" in switches:
        for m in re.finditer(";", body):
            found.append((m.start(), "!semicolon", ";"))
    hits = []
    for offset, term, matched in sorted(found):
        line, col = where(offset)
        hits.append({"line": line, "col": col, "term": term, "text": matched})
    return hits


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft")
    ap.add_argument("--style")
    ap.add_argument("--extra", action="append")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    ws = os.environ.get("AI_CMO_WORKSPACE") or "workspace"
    style = a.style or os.path.join(ws, "company-context", "communication-style.md")
    terms, switches = load_terms(style, a.extra)
    try:
        with open(a.draft, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        fail("draft not found: %s" % a.draft)
    hits = scan(text, terms, switches)
    if a.json:
        print(json.dumps({"draft": a.draft, "hits": hits}, indent=2))
    elif hits:
        for h in hits:
            print("%s:%d:%d  %s  (%r)" % (a.draft, h["line"], h["col"], h["term"], h["text"]))
        print("\n%d banned term hit(s)." % len(hits))
    else:
        print("%s: clean against %d terms%s." % (
            a.draft, len(terms), (" plus " + ", ".join(sorted(switches))) if switches else ""))
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
