#!/usr/bin/env python3
"""Tests for inventory_channels.py on a temporary home directory built here at run time (no forge is asked).

  python3 -I study/test_inventory_channels.py          (from research/company/004-how-agents-collaborate)
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inventory_channels as ic  # noqa: E402


def git(path, *args):
    subprocess.run(["git", "-C", path, *args], check=True, capture_output=True,
                   env=dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null"))


class Inventory(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = self.tmp.name
        self.addCleanup(self.tmp.cleanup)

    def run_script(self):
        out = os.path.join(self.home, "out.json")
        done = subprocess.run([sys.executable, "-I", os.path.join(HERE, "inventory_channels.py"), out, "--home", self.home,
                               "--no-forge"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(out, encoding="utf-8") as f:
            return json.load(f)

    def test_with_no_repository_only_pull_request_comments_are_linkable(self):
        for rel in ("orchestrator", ".local/state/cc-orchestrator", ".claude/projects"):
            os.makedirs(os.path.join(self.home, rel))
        r = self.run_script()
        self.assertEqual([c["channel"] for c in r["channels"] if c["linkable"]], ["pull request comments"])
        self.assertEqual((r["linkable_count"], r["supported"]), (1, True))

    def test_a_repository_with_a_remote_makes_its_channel_linkable(self):
        path = os.path.join(self.home, "orchestrator")
        os.makedirs(path)
        git(path, "init", "-q")
        git(path, "remote", "add", "origin", "https://example.org/x.git")
        r = self.run_script()
        self.assertIn("handoff files", [c["channel"] for c in r["channels"] if c["linkable"]])

    def test_a_repository_with_no_remote_is_not_enough(self):
        path = os.path.join(self.home, "orchestrator")
        os.makedirs(path)
        git(path, "init", "-q")
        r = self.run_script()
        self.assertNotIn("handoff files", [c["channel"] for c in r["channels"] if c["linkable"]])

    def test_the_hypothesis_fails_with_three_or_more_linkable_channels(self):
        for rel in ("orchestrator", ".local/state/cc-orchestrator"):
            path = os.path.join(self.home, rel)
            os.makedirs(path)
            git(path, "init", "-q")
            git(path, "remote", "add", "origin", "https://example.org/x.git")
        r = self.run_script()
        self.assertEqual((r["linkable_count"], r["supported"]), (3, False))


if __name__ == "__main__":
    unittest.main()
