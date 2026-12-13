#!/usr/bin/env python3
"""Compare the write-capable tools you have connected with the `ask` and `deny` rules in
.claude/settings.json and .claude/settings.local.json. It reads rule text only, so it
can't tell whether a session's permission mode honors those rules.
Python 3.9+, standard library only.

Usage:
  send_gate_check.py TOOL [TOOL ...] [--settings-dir .claude] [--suggest] [--json]
  send_gate_check.py --tools-file FILE

TOOL is a full tool name such as mcp__claude_ai_Gmail__send_message. Pass every
connected MCP tool. Read-only tools are ignored. A write tool counts as covered when an
`ask` or `deny` rule names it exactly, names its whole server (mcp__server), or uses
mcp__server__*.

Exit 0 when every write tool is covered, 1 when any is not, 2 on a usage error.

Limit: this only sees tool names you pass in. A shell command, a CLI, or a server you
did not list can still send. Keep the human review step.
"""
import argparse
import json
import os
import re
import sys

WRITE = re.compile(
    r"(^|_|-)(send|post|publish|reply|forward|share|invite|create|update|upload|schedule|delete|"
    r"trash|remove|archive|write|submit|enroll|add|set|manage|edit|move|approve|cancel|pay|"
    r"transfer|respond|import|duplicate|restore|disconnect|unsubscribe|mark)(_|-|$)", re.I)


def fail(msg):
    print("send_gate_check: " + msg, file=sys.stderr)
    sys.exit(2)


def load_rules(settings_dir):
    rules = {"allow": [], "ask": [], "deny": []}
    found = False
    for name in ("settings.json", "settings.local.json"):
        path = os.path.join(settings_dir, name)
        if not os.path.exists(path):
            continue
        found = True
        try:
            with open(path, encoding="utf-8") as fh:
                perms = json.load(fh).get("permissions", {})
        except (ValueError, OSError) as exc:
            fail("cannot read %s: %s" % (path, exc))
        for k in rules:
            rules[k].extend(perms.get(k, []))
    if not found:
        fail("no settings.json in %s" % settings_dir)
    return rules


def server_of(tool):
    parts = tool.split("__")
    return "__".join(parts[:2]) if tool.startswith("mcp__") and len(parts) >= 3 else None


def matches(rule, tool):
    if rule == tool:
        return True
    srv = server_of(tool)
    return bool(srv) and rule in (srv, srv + "__*")


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tools", nargs="*")
    ap.add_argument("--tools-file")
    ap.add_argument("--settings-dir", default=".claude")
    ap.add_argument("--suggest", action="store_true", help="print ask rules to add")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    tools = list(a.tools)
    if a.tools_file:
        with open(a.tools_file, encoding="utf-8") as fh:
            tools += [t.strip() for t in fh if t.strip()]
    if not tools and not sys.stdin.isatty():
        tools = [t.strip() for t in sys.stdin if t.strip()]
    if not tools:
        fail("pass the connected tool names as arguments, with --tools-file, or on stdin")
    rules = load_rules(a.settings_dir)
    writes = sorted({t for t in tools if WRITE.search(t.split("__")[-1])})
    covered, uncovered, allowed = [], [], []
    for t in writes:
        if any(matches(r, t) for r in rules["deny"] + rules["ask"]):
            covered.append(t)
        else:
            uncovered.append(t)
            if any(matches(r, t) for r in rules["allow"]):
                allowed.append(t)
    if a.json:
        print(json.dumps({"write_tools": writes, "covered": covered, "uncovered": uncovered,
                          "allowed_without_asking": allowed}, indent=2))
    else:
        print("%d tool(s) checked, %d look like writes, %d covered by ask or deny." %
              (len(tools), len(writes), len(covered)))
        for t in uncovered:
            print("  NOT COVERED%s: %s" % (" (and on the allow list)" if t in allowed else "", t))
        if a.suggest and uncovered:
            print("\nAdd to permissions.ask in .claude/settings.json:")
            print(json.dumps(uncovered, indent=2))
        print("\nA shell command or a server not listed here can still send. Keep the review step.")
    return 1 if uncovered else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
