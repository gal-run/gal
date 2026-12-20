#!/usr/bin/env python3
"""Tests for measure_origin.py on a repository built here at run time, with known authors, committers and trailers.

  python3 -I study/test_measure_origin.py          (from research/company/004-how-agents-collaborate)
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import measure_origin as mo  # noqa: E402

BASE = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")


def git(path, *args, author=None, committer=None):
    env = dict(BASE)
    if author:
        env.update(GIT_AUTHOR_NAME="A", GIT_AUTHOR_EMAIL=author)
    if committer:
        env.update(GIT_COMMITTER_NAME="C", GIT_COMMITTER_EMAIL=committer)
    return subprocess.run(["git", "-C", path, *args], env=env, capture_output=True, text=True, check=True).stdout


def commit(path, n, message, author, committer):
    with open(os.path.join(path, "f"), "a", encoding="utf-8") as f:
        f.write(f"{n}\n")
    git(path, "add", "f", author=author, committer=committer)
    git(path, "commit", "-q", "-m", message, author=author, committer=committer)


def build(path):
    git(path, "init", "-q", "-b", "main")
    commit(path, 0, "base", "z@example.org", "z@example.org")
    git(path, "tag", "-a", "-m", "v1.0", "v1.0", author="z@example.org", committer="z@example.org")
    commit(path, 1, "one", "a@intel.com", "m@kernel.org")
    commit(path, 2, "two\n\nReported-by: Carol <carol@x.org>\n", "b@gmail.com", "b@gmail.com")
    commit(path, 3, "three\n\nSuggested-by: Xavier <x@x.org>\n", "c@intel.com", "m@kernel.org")
    commit(path, 4, "four\n\nReported-by: syzbot <syzbot@x.org>\nRequested-by: Yara <y@x.org>\n", "d@amd.com", "m2@amd.com")
    commit(path, 5, "five", "e@kernel.org", "e@kernel.org")
    git(path, "tag", "-a", "-m", "v1.1", "v1.1", author="z@example.org", committer="z@example.org")


class Origin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        build(cls.tmp.name)
        cls.gd = os.path.join(cls.tmp.name, ".git")
        cls.m = mo.measure(mo.scan(cls.gd, "v1.0..v1.1"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_company_addresses(self):
        self.assertEqual(self.m["non_merge_commits"], 5)
        self.assertAlmostEqual(self.m["H14"], 3 / 5)               # two intel and one amd; gmail and kernel.org are personal

    def test_concentration(self):
        self.assertEqual(self.m["H15_largest_domain"], "intel.com")
        self.assertAlmostEqual(self.m["H15_largest"], 2 / 5)
        self.assertAlmostEqual(self.m["H15_top10"], 1.0)

    def test_reports_and_acceptance(self):
        self.assertAlmostEqual(self.m["H16"], 2 / 5)               # Carol and the syzbot report
        self.assertAlmostEqual(self.m["H17"], 3 / 5)               # the self-committed two (b, e) are not "applied by another"

    def test_reported_items(self):
        self.assertEqual((self.m["D5_authors"], self.m["D5_committers"]), (5, 4))
        self.assertAlmostEqual(self.m["D6_top20_committers"], 1.0)
        self.assertAlmostEqual(self.m["D8_suggested_by"], 1 / 5)
        self.assertAlmostEqual(self.m["D8_requested_by"], 1 / 5)

    def test_verdicts_against_the_registered_thresholds(self):
        self.assertEqual(mo.verdict(self.m), {"H14": False, "H15": False, "H16": True, "H17": False})

    def test_personal_domains(self):
        for d in ("gmail.com", "yahoo.co.jp", "outlook.com", "kernel.org", "GMX.de", "proton.me"):
            self.assertTrue(mo.PERSONAL.match(d.lower()), d)
        for d in ("intel.com", "linaro.org", "mail.kernel.org", "amd.com"):
            self.assertFalse(mo.PERSONAL.match(d), d)

    def test_command_line_writes_the_data_file(self):
        out = os.path.join(self.tmp.name, "out.json")
        done = subprocess.run([sys.executable, "-I", os.path.join(HERE, "measure_origin.py"), self.gd, out, "--cycles", "1"],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(out, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual((data["from"], data["to"], data["non_merge_commits"]), ("v1.0", "v1.1", 5))


if __name__ == "__main__":
    unittest.main()
