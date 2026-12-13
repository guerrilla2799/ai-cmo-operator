"""Tests for the five AI CMO scripts. Standard library only.

Run from the repo root:  python3 -m unittest discover -s tests -v
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEALTH = os.path.join(ROOT, "skills", "cmo-health", "scripts", "health.py")
BANNED = os.path.join(ROOT, "skills", "cmo-voice", "scripts", "banned_terms.py")
CLAIMS = os.path.join(ROOT, "skills", "cmo-claims", "scripts", "extract_claims.py")
GATE = os.path.join(ROOT, "skills", "ai-cmo", "scripts", "send_gate_check.py")
INIT = os.path.join(ROOT, "skills", "ai-cmo", "scripts", "init_workspace.py")


def run(script, *args, cwd=None):
    p = subprocess.run([sys.executable, script] + list(args), capture_output=True, text=True, cwd=cwd)
    return p.returncode, p.stdout + p.stderr


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(textwrap.dedent(text).lstrip("\n"))


def slurp(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def dump(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def entry(cid, date, rule):
    return "## %s · %s · process\n- Wrong: x\n- Rule: %s\n- Applies to: cmo-brief\n- Source: session wrap\n\n" % (cid, date, rule)


class Workspace(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.ws = os.path.join(self.tmp, "workspace")
        shutil.copytree(os.path.join(ROOT, "templates"), self.ws)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def add_corrections(self, *entries):
        path = os.path.join(self.ws, "memory", "CORRECTIONS.md")
        text = slurp(path)
        marker = "<!-- New entries go below this line"
        head, tail = text.split(marker, 1)
        line_end = tail.index("-->") + 3
        text = head + marker + tail[:line_end] + "\n\n" + "".join(reversed(entries)) + tail[line_end:]
        dump(path, text)

    def set_marker(self, cid, date):
        path = os.path.join(self.ws, "memory", "CORRECTIONS-INDEX.md")
        text = re.sub(r"(?m)^Promoted through: .*$", "Promoted through: " + cid, slurp(path))
        text = re.sub(r"(?m)^Last promotion: .*$", "Last promotion: " + date, text)
        dump(path, text)


class HealthTests(Workspace):
    def h(self, *args):
        return run(HEALTH, *args, "--workspace", self.ws)

    def test_empty_log(self):
        self.assertEqual(self.h("next-id"), (0, "C-0001\n"))
        code, out = self.h("unpromoted", "--count")
        self.assertEqual(out.strip(), "0")

    def test_fenced_example_is_not_an_entry(self):
        code, out = self.h("unpromoted", "--count")
        self.assertEqual(out.strip(), "0")

    def test_promotion_loop_by_id(self):
        # Two corrections on one day, promoted. A third the same day, after promotion.
        self.add_corrections(entry("C-0001", "2026-12-01", "one"), entry("C-0002", "2026-12-01", "two"))
        self.assertEqual(self.h("unpromoted", "--count")[1].strip(), "2")
        self.set_marker("C-0002", "2026-12-01")
        self.assertEqual(self.h("unpromoted", "--count")[1].strip(), "0")
        self.add_corrections(entry("C-0003", "2026-12-01", "three"))
        code, out = self.h("unpromoted")
        self.assertIn("C-0003", out)
        self.assertNotIn("C-0002 ·", out)
        self.assertEqual(self.h("next-id")[1].strip(), "C-0004")
        self.set_marker("C-0003", "2026-12-01")
        self.assertIn("Nothing to promote", self.h("unpromoted")[1])

    def test_duplicate_id_is_an_error(self):
        self.add_corrections(entry("C-0001", "2026-12-01", "a"), entry("C-0001", "2026-12-02", "b"))
        self.assertEqual(self.h("next-id")[0], 2)

    def test_report_flags(self):
        self.add_corrections(*[entry("C-%04d" % i, "2026-10-01", "r") for i in range(1, 16)])
        state = os.path.join(self.ws, "memory", "STATE.md")
        with open(state, "a", encoding="utf-8") as fh:
            fh.write("\n## 2026-10-01 · session\n- NOT SENT: launch email (since 2026-10-01)\n")
        code, out = run(HEALTH, "report", "--workspace", self.ws, "--today", "2026-11-20", "--json")
        self.assertEqual(code, 1)
        flags = " ".join(json.loads(out)["flags"])
        for f in ("LOOP_DEAD", "PROMOTE_DUE", "STATE_STALE", "STALE_CONTEXT", "NOT_SENT_AGING"):
            self.assertIn(f, flags)

    def test_healthy_week(self):
        self.add_corrections(entry("C-0001", "2026-12-08", "a"), entry("C-0002", "2026-12-10", "b"))
        for name in os.listdir(os.path.join(self.ws, "company-context")):
            p = os.path.join(self.ws, "company-context", name)
            dump(p, slurp(p).replace("Last reviewed: never", "Last reviewed: 2026-12-01"))
        with open(os.path.join(self.ws, "memory", "STATE.md"), "a", encoding="utf-8") as fh:
            fh.write("\n## 2026-12-10 · session\n- Done: brief\n")
        code, out = run(HEALTH, "report", "--workspace", self.ws, "--today", "2026-12-12")
        self.assertEqual(code, 0, out)

    def state(self, blocks, archive=None):
        path = os.path.join(self.ws, "memory", "STATE.md")
        dump(path, slurp(path) + "\n" + blocks)
        if archive is not None:
            dump(os.path.join(self.ws, "memory", "STATE-archive.md"), archive)

    def test_not_sent_reads_newest_block(self):
        self.state("## 2026-12-10 · session\n- Sent: deck\n- Corrections: none this session\n\n"
                   "## 2026-12-01 · session\n- NOT SENT: deck (since 2026-11-20)\n\n"
                   "## 2026-11-25 · session\n- NOT SENT: deck (since 2026-11-20)\n")
        code, out = run(HEALTH, "report", "--workspace", self.ws, "--today", "2026-12-12", "--json")
        self.assertEqual(json.loads(out)["not_sent_aging"], [])
        self.state("## 2026-12-12 · session\n- NOT SENT: memo (since 2026-12-01)\n")
        code, out = run(HEALTH, "report", "--workspace", self.ws, "--today", "2026-12-12", "--json")
        self.assertEqual(len(json.loads(out)["not_sent_aging"]), 1)

    def test_loop_dead_counts_archived_blocks(self):
        recent = "".join("## 2026-12-%02d · session\n- Corrections: none this session\n\n" % d
                         for d in range(12, 2, -1))
        self.state(recent, archive="## 2026-11-01 · session\n- Corrections: none this session\n")
        code, out = run(HEALTH, "report", "--workspace", self.ws, "--today", "2026-12-12", "--json")
        self.assertTrue(any(f.startswith("LOOP_DEAD") for f in json.loads(out)["flags"]), out)

    def test_malformed_heading_is_an_error(self):
        path = os.path.join(self.ws, "memory", "CORRECTIONS.md")
        dump(path, slurp(path) + "\n## C-0001 2026-12-01 process\n- Rule: x\n")
        code, out = run(HEALTH, "unpromoted", "--count", "--workspace", self.ws)
        self.assertEqual(code, 2)
        self.assertIn("valid entry heading", out)

    def test_bad_date_is_an_error(self):
        self.add_corrections(entry("C-0001", "2026-13-45", "x"))
        code, out = run(HEALTH, "report", "--workspace", self.ws, "--today", "2026-12-12")
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", out)

    def test_missing_workspace(self):
        self.assertEqual(run(HEALTH, "report", "--workspace", os.path.join(self.tmp, "nope"))[0], 2)

    def test_missing_state_is_an_error(self):
        os.remove(os.path.join(self.ws, "memory", "STATE.md"))
        code, out = self.h("report")
        self.assertEqual(code, 2, out)

    def test_missing_company_context_is_an_error(self):
        shutil.rmtree(os.path.join(self.ws, "company-context"))
        code, out = self.h("report")
        self.assertEqual(code, 2, out)


class BannedTermsTests(Workspace):
    def style(self):
        return os.path.join(self.ws, "company-context", "communication-style.md")

    def draft(self, text):
        p = os.path.join(self.tmp, "draft.md")
        write(p, text)
        return p

    def test_seeded_term_fails(self):
        code, out = run(BANNED, self.draft("We leverage data.\n"), "--style", self.style())
        self.assertEqual(code, 1)
        self.assertIn("leverage", out)

    def test_clean_draft_passes(self):
        self.assertEqual(run(BANNED, self.draft("We use data.\n"), "--style", self.style())[0], 0)

    def test_code_and_word_boundaries(self):
        d = self.draft("Run `leverage` here.\n\n```\nleverage\n```\nRobustness is a word.\n")
        self.assertEqual(run(BANNED, d, "--style", self.style())[0], 0)

    def test_quoted_term_counts(self):
        code, out = run(BANNED, self.draft("We call it 'leverage'.\n"), "--style", self.style())
        self.assertEqual(code, 1, out)

    def test_other_code_forms_are_skipped(self):
        d = self.draft("~~~\nleverage\n~~~\n\n  ```\n  leverage\n  ```\n\nUse ``a ` leverage`` here.\n")
        code, out = run(BANNED, d, "--style", self.style())
        self.assertEqual(code, 0, out)

    def test_contraction_is_not_a_term(self):
        code, out = run(BANNED, self.draft("They're here.\n"), "--style", self.style(), "--extra", "re")
        self.assertEqual(code, 0, out)

    def test_wrapped_phrase_counts(self):
        code, out = run(BANNED, self.draft("Fine, but at the end of\nthe day it ships.\n"), "--style", self.style())
        self.assertEqual(code, 1, out)
        self.assertIn("at the end of the day", out)

    def test_wrapped_code_span_is_skipped(self):
        d = self.draft("Use `a\nleverage` here.\n\n`b\n\nleverage` counts.\n")
        code, out = run(BANNED, d, "--style", self.style(), "--json")
        self.assertEqual(code, 1, out)
        self.assertEqual([h["line"] for h in json.loads(out)["hits"]], [6])

    def test_em_dash_switch(self):
        code, out = run(BANNED, self.draft("Fast — and cheap.\n"), "--style", self.style())
        self.assertEqual(code, 1)
        self.assertIn("!em-dash", out)

    def test_no_block_is_an_error(self):
        bad = os.path.join(self.tmp, "style.md")
        write(bad, "# Style\nNo list here.\n")
        self.assertEqual(run(BANNED, self.draft("x\n"), "--style", bad)[0], 2)


class ClaimsTests(Workspace):
    REGISTER = """
    | ID | Type | Claim | Value | Source | Cleared | As of |
    |---|---|---|---|---|---|---|
    | R-001 | number | Customers live | 140 customers | crm.csv | external | 2026-11-30 |
    | R-002 | number | ARR | $2.4M | finance | internal | 2026-11-30 |
    | R-003 | number | Win rate | 31% | crm.csv | no | 2026-11-30 |
    | R-004 | customer | Logo | Example Freight Co | release | no | 2026-10-02 |
    | R-005 | quote | Ops lead | We were live in nine days and nobody had to babysit it. | call | external | 2026-11-14 |
    | R-006 | number | Setup fee | $0 | price list | external | 2026-11-30 |
    | R-007 | number | Seats | 140 seats | crm.csv | external: no | 2026-11-30 |
    | R-008 | number | Sites | 12 sites |  | external | 2026-11-30 |

    ```text
    | R-999 | number | Example only | 77% | none | external | 2026-01-01 |
    ```
    """

    def setUp(self):
        super().setUp()
        self.reg = os.path.join(self.tmp, "register.md")
        write(self.reg, self.REGISTER)

    def check(self, text, *extra):
        d = os.path.join(self.tmp, "d.md")
        write(d, text)
        code, out = run(CLAIMS, d, "--register", self.reg, "--json", *extra)
        return code, json.loads(out)

    def status(self, data, kind):
        return [c["status"] for c in data["claims"] if c["kind"] == kind]

    def test_cleared_claims_pass(self):
        code, data = self.check('We have 140 customers. "We were live in nine days and nobody had to babysit it."\n')
        self.assertEqual(code, 0, data)

    def test_seeded_figures(self):
        code, data = self.check("ARR is $2.4M, win rate 31%, and 77% of reps agree. We grew 3x.\n")
        self.assertEqual(code, 1)
        statuses = {c["text"]: c["status"] for c in data["claims"]}
        self.assertEqual(statuses["$2.4M"], "sourced-not-cleared")
        self.assertEqual(statuses["31%"], "sourced-not-cleared")
        self.assertEqual(statuses["77%"], "no-source")
        self.assertEqual(statuses["3x"], "no-source")

    def test_internal_audience(self):
        code, data = self.check("ARR is $2,410,000.\n", "--internal")
        self.assertEqual(code, 0, data)

    def test_altered_quote(self):
        code, data = self.check('"We were live in ten days and nobody had to babysit it."\n')
        self.assertEqual(code, 1)
        self.assertEqual(self.status(data, "quote"), ["altered-quote"])

    def test_uncleared_customer_name(self):
        code, data = self.check("Example Freight Co cut onboarding time.\n")
        self.assertEqual(code, 1)
        self.assertEqual(self.status(data, "name"), ["sourced-not-cleared"])

    def test_money_needs_same_currency_and_2_percent(self):
        code, data = self.check("ARR is €2.4M, or $2.5M.\n", "--internal")
        self.assertEqual(code, 1)
        self.assertEqual(self.status(data, "money"), ["no-source", "no-source"])

    def test_exact_zero(self):
        code, data = self.check("The setup fee is $0.\n")
        self.assertEqual(code, 0, data)

    def test_clearance_must_be_exact_and_sourced(self):
        code, data = self.check("We have 140 seats across 12 sites.\n")
        self.assertEqual(code, 1)
        self.assertEqual(self.status(data, "count"), ["sourced-not-cleared", "sourced-not-cleared"])

    def test_short_and_wrapped_quotes(self):
        code, data = self.check('He said "We saved months".\n\n"We were live in ten days\nand nobody had to babysit it."\n')
        self.assertEqual(code, 1)
        quotes = [(c["line"], c["status"]) for c in data["claims"] if c["kind"] == "quote"]
        self.assertEqual(quotes, [(1, "no-source"), (3, "altered-quote")])

    def test_missing_register_is_an_error(self):
        d = os.path.join(self.tmp, "d.md")
        write(d, "Example Freight Co is live.\n")
        code, out = run(CLAIMS, d, "--register", os.path.join(self.tmp, "nope.md"))
        self.assertEqual(code, 2, out)

    def test_sign_matters(self):
        code, data = self.check("Win rate moved -31% and ARR -$2.4M.\n", "--internal")
        self.assertEqual(code, 1)
        self.assertEqual(self.status(data, "percent"), ["no-source"])
        self.assertEqual(self.status(data, "money"), ["no-source"])

    def test_quote_case_matters(self):
        code, data = self.check('"we were live in nine days and nobody had to babysit it."\n')
        self.assertEqual(code, 1)
        self.assertEqual(self.status(data, "quote"), ["altered-quote"])

    def test_scaled_count(self):
        code, data = self.check("We reach 1 million customers and 1.5k users.\n")
        self.assertEqual(code, 1)
        self.assertEqual(self.status(data, "count"), ["no-source", "no-source"])

    def test_dates_never_block(self):
        code, data = self.check("Planned for Q3 2026.\n")
        self.assertEqual(code, 0)
        self.assertEqual(self.status(data, "date"), ["note"])


class SendGateTests(Workspace):
    def setUp(self):
        super().setUp()
        self.settings = os.path.join(self.tmp, ".claude")
        write(os.path.join(self.settings, "settings.json"), json.dumps({"permissions": {
            "allow": ["mcp__crm__update_record"],
            "ask": ["mcp__claude_ai_Gmail__send_message", "mcp__slack__*", "mcp__luma"]}}))

    def gate(self, *tools):
        code, out = run(GATE, *tools, "--settings-dir", self.settings, "--json")
        return code, json.loads(out)

    def test_covered(self):
        code, data = self.gate("mcp__claude_ai_Gmail__send_message", "mcp__slack__post_message",
                               "mcp__luma__create_blast", "mcp__claude_ai_Gmail__search_threads")
        self.assertEqual(code, 0, data)
        self.assertNotIn("mcp__claude_ai_Gmail__search_threads", data["write_tools"])

    def test_other_server_name_is_flagged(self):
        code, data = self.gate("mcp__mygmail__send_email")
        self.assertEqual(code, 1)
        self.assertEqual(data["uncovered"], ["mcp__mygmail__send_email"])

    def test_allowed_write_is_flagged(self):
        code, data = self.gate("mcp__crm__update_record")
        self.assertEqual(code, 1)
        self.assertEqual(data["allowed_without_asking"], ["mcp__crm__update_record"])

    def test_shipped_settings_parse(self):
        code, out = run(GATE, "mcp__claude_ai_Gmail__send_message", "--settings-dir",
                        os.path.join(ROOT, ".claude"))
        self.assertEqual(code, 0, out)


class InitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        shutil.copytree(os.path.join(ROOT, "templates"), os.path.join(self.tmp, "templates"))
        subprocess.run(["git", "init", "-q"], cwd=self.tmp, check=True)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_creates_and_never_overwrites(self):
        write(os.path.join(self.tmp, ".gitignore"), "/workspace/\n")
        code, out = run(INIT, cwd=self.tmp)
        self.assertEqual(code, 0, out)
        ident = os.path.join(self.tmp, "workspace", "company-context", "identity.md")
        self.assertTrue(os.path.exists(ident))
        self.assertTrue(os.path.isdir(os.path.join(self.tmp, "workspace", "inputs")))
        dump(ident, "filled in")
        code, out = run(INIT, cwd=self.tmp)
        self.assertEqual(slurp(ident), "filled in")
        self.assertIn("Created 0 file(s)", out)

    def test_warns_when_git_would_track_it(self):
        code, out = run(INIT, cwd=self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("WARNING", out)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "workspace", "memory", "STATE.md")))

    def test_partly_ignored_workspace_is_refused(self):
        write(os.path.join(self.tmp, ".gitignore"), "/workspace/memory/\n")
        self.assertEqual(run(INIT, cwd=self.tmp)[0], 1)

    def test_extension_only_ignore_is_refused(self):
        write(os.path.join(self.tmp, ".gitignore"), "/workspace/**/*.md\n")
        code, out = run(INIT, cwd=self.tmp)
        self.assertEqual(code, 1, out)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "workspace", "memory", "STATE.md")))

    def test_missing_git_is_refused(self):
        write(os.path.join(self.tmp, ".gitignore"), "/workspace/\n")
        empty = os.path.join(self.tmp, "nogit")
        os.mkdir(empty)
        p = subprocess.run([sys.executable, INIT], capture_output=True, text=True, cwd=self.tmp,
                           env=dict(os.environ, PATH=empty))
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("git isn't installed", p.stdout + p.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "workspace", "memory", "STATE.md")))

    def test_tracked_file_is_refused(self):
        write(os.path.join(self.tmp, "workspace", "company-context", "identity.md"), "x")
        subprocess.run(["git", "add", "-f", "workspace"], cwd=self.tmp, check=True)
        write(os.path.join(self.tmp, ".gitignore"), "/workspace/\n")
        code, out = run(INIT, cwd=self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("already tracks", out)

    def test_own_private_repo(self):
        write(os.path.join(self.tmp, ".gitignore"), "/workspace/\n")
        self.assertEqual(run(INIT, cwd=self.tmp)[0], 0)
        ws = os.path.join(self.tmp, "workspace")
        subprocess.run(["git", "init", "-q"], cwd=ws, check=True)
        subprocess.run(["git", "add", "-A"], cwd=ws, check=True)
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"],
                       cwd=ws, check=True)
        code, out = run(INIT, cwd=self.tmp)
        self.assertEqual(code, 0, out)
        os.remove(os.path.join(self.tmp, ".gitignore"))
        self.assertEqual(run(INIT, cwd=self.tmp)[0], 1)


if __name__ == "__main__":
    unittest.main()
