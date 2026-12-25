#!/usr/bin/env python3
"""Tests of issues_page.py. git-bug is a stand-in here: a program that answers with what v0.12.0 answered."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(os.environ.get("ISSUES_PAGE", Path(__file__).resolve().parent / "issues_page.py"))
ME = {"name": "GAL maintainers"}


def issue(n, title, *labels, more=(), at=1798135877):
    return {"id": f"{n:07x}" + "0" * 57, "human_id": f"{n:07x}", "create_time": {"timestamp": at + n}, "status": "open", "labels": list(labels), "title": title,
            "comments": [{"author": ME, "message": f"What {title} is about.\n\nDone when it is.\n"}, *({"author": {"name": who}, "message": said} for who, said in more)]}


class Page(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.t = Path(tmp.name)
        (self.t / "docs/process").mkdir(parents=True)
        (self.t / "scripts").mkdir()
        shutil.copyfile(SCRIPT, self.t / "scripts/issues_page.py")
        self.file = self.t / "docs/process/open-issues.md"
        tool = self.t / "bin/git-bug"
        tool.parent.mkdir()
        tool.write_text(f"#!{sys.executable}\nimport json, sys\nrows = json.load(open({str(self.t / 'issues.json')!r}))\n"
                        "bug, what, *rest = sys.argv[1:]\nassert (bug, rest) == ('bug', ['--format', 'json']) or (bug, what, rest[1:]) == ('bug', 'show', ['--format', 'json']), sys.argv\n"
                        "print(json.dumps(next(r for r in rows if r['id'] == rest[0]) if what == 'show' else [{'id': r['id']} for r in rows if what == 'status:' + r['status']] or None))\n")
        tool.chmod(0o755)

    def run_it(self, *issues, args=()):
        (self.t / "issues.json").write_text(json.dumps(issues))
        r = subprocess.run([sys.executable, "-I", str(self.t / "scripts/issues_page.py"), *args], capture_output=True, text=True, env={"PATH": str(self.t / "bin")})
        return r.returncode, r.stdout + r.stderr

    def test_the_page_shows_every_open_issue_whole_and_the_first_tasks_first(self):
        closed = {**issue(3, "Old", "good-first-task"), "status": "closed"}
        self.assertEqual(self.run_it(issue(2, "Later", "product"), issue(1, "Early", "product", "bug"), closed, issue(4, "Easy", "checks", "good-first-task")), (0, ""))
        text = self.file.read_text()
        self.assertEqual([line for line in text.splitlines() if line.startswith("#")], ["# Open issues", "## Good for a first patch", "### Easy", "## The others", "### Early", "### Later"])
        self.assertIn("### Early\n\n`0000001` · product · bug · opened on 24 December 2026\n\nWhat Early is about.\n\nDone when it is.\n\n### Later\n", text)
        self.assertIn("`0000004` · checks · opened on", text)

    def test_a_comment_shows_who_wrote_it(self):
        self.run_it(issue(1, "A", more=[("Maya", "It is the cache.\n")]))
        self.assertTrue(self.file.read_text().endswith("Done when it is.\n\n**Maya** added:\n\nIt is the cache.\n"))

    def test_a_title_is_text(self):
        self.run_it(issue(1, "a *.pem, a_b_ and [x](y) <b>"))
        self.assertIn(r"### a \*.pem, a\_b\_ and \[x\](y) \<b\>" + "\n", self.file.read_text())

    def test_no_open_issue(self):
        self.assertEqual(self.run_it(), (0, ""))
        self.assertTrue(self.file.read_text().endswith("No issue is open.\n"))

    def test_check_writes_nothing_and_says_when_the_page_is_behind(self):
        code, said = self.run_it(issue(1, "A"), args=["--check"])
        self.assertEqual((code, self.file.exists()), (1, False))
        self.run_it(issue(1, "A"))
        self.assertEqual(self.run_it(issue(1, "A"), args=["--check"]), (0, ""))
        before = self.file.read_text()
        code, said = self.run_it(issue(1, "A"), issue(2, "B"), args=["--check"])
        self.assertEqual((code, self.file.read_text()), (1, before))
        self.assertIn("does not say what the issues say", said)

    def test_git_bug_failing_writes_nothing(self):
        (self.t / "bin/git-bug").write_text("#!/bin/sh\necho null\nexit 1\n")   # "no issue", and then a failure: not an empty page
        self.assertNotEqual(self.run_it(issue(1, "A"))[0], 0)
        self.assertFalse(self.file.exists())


if __name__ == "__main__":
    unittest.main()
