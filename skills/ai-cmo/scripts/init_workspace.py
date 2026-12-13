#!/usr/bin/env python3
"""Create the private workspace from templates/. Never overwrites a file.
Python 3.9+, standard library only.

Usage:
  init_workspace.py [--workspace DIR] [--templates DIR]

Checks git first. Inside a git repository, the workspace folder itself must be ignored,
and git must track nothing in it yet. If either fails, or git is missing or can't answer,
it copies nothing. Then it copies templates/company-context, templates/memory and
templates/ground-truth into the workspace and creates inputs/ and outputs/.

Exit 0 on success, 1 when git would track the workspace or can't confirm it won't,
2 on a usage error.
"""
import argparse
import os
import shutil
import subprocess
import sys

PARTS = ("company-context", "memory", "ground-truth")
FOLDERS = ("inputs", "outputs", os.path.join("outputs", "checks"), os.path.join("outputs", "drafts"))


def git(args, cwd):
    return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)


def repo_top(path):
    """(top, problem): the repository root above path, or (None, None) outside any repository."""
    r = git(["rev-parse", "--show-toplevel"], path)
    if r.returncode == 0:
        return r.stdout.strip(), None
    if "not a git repository" in r.stderr.lower():
        return None, None
    return None, "git couldn't inspect %s: %s" % (path, r.stderr.strip() or "rev-parse failed")


def git_problem(ws):
    """None when git can't pick up company data from the workspace, else the reason it could."""
    try:
        top, problem = repo_top(ws)
    except FileNotFoundError:
        return "git isn't installed or isn't on PATH, so nothing can confirm the workspace stays out of commits"
    if problem:
        return problem
    if top is None:
        print("The workspace isn't inside a git repository, so git can't track it.")
        return None
    if os.path.realpath(top) == os.path.realpath(ws):
        # The private route in INSTALL.md: the workspace is its own repository. The repository
        # around it must still ignore it.
        parent = os.path.dirname(os.path.realpath(ws))
        outer, problem = repo_top(parent)
        if problem:
            return problem
        if outer is not None:
            r = git(["check-ignore", "-q", "--", os.path.basename(os.path.realpath(ws))], parent)
            if r.returncode == 1:
                return "the repository around the workspace would pick it up"
            if r.returncode != 0:
                return "git check-ignore failed: %s" % (r.stderr.strip() or "exit %d" % r.returncode)
        print("The workspace is its own git repository, and nothing around it tracks it.")
        return None
    tracked = git(["ls-files", "--", "."], ws)
    if tracked.returncode != 0:
        return "git ls-files failed: %s" % tracked.stderr.strip()
    if tracked.stdout.strip():
        return "git already tracks files in the workspace, starting with %s" % tracked.stdout.splitlines()[0]
    # Ignoring the folder itself covers every file type. A rule like *.md would leave
    # CSV exports in inputs/ trackable.
    rel = os.path.relpath(os.path.realpath(ws), os.path.realpath(top))
    r = git(["check-ignore", "-q", "--", rel + "/"], top)
    if r.returncode == 1:
        return "git doesn't ignore the workspace folder %s itself" % ws
    if r.returncode != 0:
        return "git check-ignore failed: %s" % (r.stderr.strip() or "exit %d" % r.returncode)
    print("git ignores the workspace. Company data stays out of commits.")
    return None


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workspace")
    ap.add_argument("--templates", default="templates")
    a = ap.parse_args(argv)
    ws = a.workspace or os.environ.get("AI_CMO_WORKSPACE") or "workspace"
    if not os.path.isdir(a.templates):
        print("init_workspace: no templates folder at %s. Run from the repo root." % a.templates,
              file=sys.stderr)
        return 2

    made_ws = not os.path.isdir(ws)
    os.makedirs(ws, exist_ok=True)
    problem = git_problem(ws)
    if problem:
        if made_ws and not os.listdir(ws):
            os.rmdir(ws)
        print("\nWARNING: %s. Nothing was copied. Git must ignore the workspace and track nothing in it "
              "before any company data goes in. Fix that, then run this again." % problem)
        return 1

    created, kept = [], []
    for part in PARTS:
        src_root = os.path.join(a.templates, part)
        for root, _, files in os.walk(src_root):
            for f in sorted(files):
                if f.startswith("."):
                    continue
                src = os.path.join(root, f)
                dst = os.path.join(ws, os.path.relpath(src, a.templates))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                if os.path.exists(dst):
                    kept.append(dst)
                else:
                    shutil.copy2(src, dst)
                    created.append(dst)
    for sub in FOLDERS:
        os.makedirs(os.path.join(ws, sub), exist_ok=True)
    print("Workspace: %s. Created %d file(s), kept %d existing." % (ws, len(created), len(kept)))
    for c in created:
        print("  + " + c)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
