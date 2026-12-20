"""Tests of study/measure_gal.py. Run: python3 -I study/test_measure_gal.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure_gal as mg  # noqa: E402

ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@x", "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@x"}


def repo_with(files, base=None):
    d = tempfile.mkdtemp()
    run = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, text=True, env=ENV).stdout.strip()  # noqa: E731
    run("init", "-q", "-b", "main")
    for name, text in files.items():
        path = os.path.join(d, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    run("add", "-A")
    run("commit", "-q", "-m", "c")
    return d, run("rev-parse", "HEAD")


class Public(unittest.TestCase):
    def test_main_and_main_with_the_open_pull_requests(self):
        d, main = repo_with({"README.md": "x", "LICENSE": "x", "SECURITY.md": "x", "VALUES.md": "x"})
        run = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, text=True, env=ENV).stdout.strip()  # noqa: E731
        run("switch", "-q", "-c", "kit")
        for name, text in (("CONTRIBUTING.md", "Your first patch\n"), ("MAINTAINERS", "A\nF:\t*\n"), ("CODE_OF_CONDUCT.md", "x"), ("docs/process/a.md", "x")):
            path = os.path.join(d, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w").write(text)
        run("add", "-A")
        run("commit", "-q", "-m", "kit")
        kit = run("rev-parse", "HEAD")
        on_main, with_prs = mg.public_view(d, main, [kit])
        self.assertEqual(on_main["count"], 1)  # SECURITY.md only
        self.assertEqual(with_prs["count"], 5)  # + contributing, conduct, owners, and the phrase read from the guide
        self.assertTrue(with_prs["artifacts"]["first_contribution_phrase"])

    def test_the_verdict_by_the_registered_thresholds(self):
        on_main = {"count": 4}
        self.assertTrue(mg.verdict(on_main, {"count": 4}, 4.0)["H6a_public_main_at_most_4"])
        self.assertFalse(mg.verdict({"count": 5}, {"count": 9}, 4.0)["H6a_public_main_at_most_4"])
        self.assertTrue(mg.verdict(on_main, {"count": 4}, 4.0)["H6b_with_prs_at_least_median"])  # exactly the median counts
        self.assertFalse(mg.verdict(on_main, {"count": 3}, 4.0)["H6b_with_prs_at_least_median"])


class Closed(unittest.TestCase):
    def test_the_closed_repository_is_reported_without_a_single_path(self):
        d, rev = repo_with({"README.md": "x", "COPYING": "x", "secret-project/CONTRIBUTING.md": "x", "docs/architecture.md": "x", "SECURITY.md": "x"})
        view = mg.closed_view(d, rev)
        self.assertEqual(sorted(k for k, v in view["artifacts"].items() if v), ["architecture", "security"])
        text = json.dumps(view)
        for leak in ("secret-project", "architecture.md", "SECURITY.md", "/"):
            self.assertNotIn(leak, text)
        self.assertTrue(all(isinstance(v, bool) for v in view["artifacts"].values()))


if __name__ == "__main__":
    unittest.main()
