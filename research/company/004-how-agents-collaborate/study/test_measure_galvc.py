#!/usr/bin/env python3
"""Tests for measure_galvc.py on a small repository built here at run time, with a stand-in for the forge's API.

  python3 -I study/test_measure_galvc.py          (from research/company/004-how-agents-collaborate)
"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure_galvc as mg  # noqa: E402


def run(path, *args, **extra):
    env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.org", GIT_COMMITTER_NAME="T",
               GIT_COMMITTER_EMAIL="t@example.org", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", **extra)
    return subprocess.run(["git", "-C", path, *args], env=env, capture_output=True, text=True, check=True).stdout


class Fixture:
    def __init__(self, path):
        self.path, self.n = path, 0
        run(path, "init", "-q", "-b", "main")

    def commit(self, message):
        self.n += 1
        with open(os.path.join(self.path, "f"), "a", encoding="utf-8") as f:
            f.write(f"{self.n}\n")
        run(self.path, "add", "f")
        run(self.path, "commit", "-q", "-m", message)

    def merge(self, branch, messages, merge_message):
        run(self.path, "checkout", "-q", "-b", branch)
        for m in messages:
            self.commit(m)
        run(self.path, "checkout", "-q", "main")
        run(self.path, "merge", "-q", "--no-ff", "-m", merge_message, branch)


def comment(login, body):
    return {"user": {"login": login}, "body": body}


CARD = comment("galvc-review", "## GAL Review: scored review of #12\n\nSCORE: 80/100")
COMMENTS = {12: [CARD], 7: [comment("galvc-seat", "looks fine"), comment("galvc-review", "not a card")], 13: [CARD]}


class MeasureGalvc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        f = Fixture(cls.tmp.name)
        f.commit("workspace recorded at the batch 1 tree")
        f.merge("t1", ["fix the thing (#12)"], "Merge GAL VC PR #12 (fix the thing)")
        f.merge("t2", ["another change\n\nSee https://vc.gal.run/galvc/enterprise/pulls/7 for the discussion."],
                "Merge GAL VC PR #7 (another change)")
        f.merge("t3", ["a change that names nothing"], "Merge branch t3")
        f.commit("stack: batch 3 = GAL VC #12 + #13")
        cls.gd = os.path.join(cls.tmp.name, ".git")
        cls.result = mg.measure(cls.gd, "main", 400, lambda n: COMMENTS[n])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_registered_shares_by_hand(self):
        r = self.result
        self.assertEqual(r["commits_read"], 5)
        self.assertEqual(r["commits_naming_a_pr"], 3)          # #12 in a subject, a /pulls/7 URL, "#12 + #13" in the batch commit
        self.assertAlmostEqual(r["H4a"], 0.6)
        self.assertEqual((r["prs_named"], r["prs_named_with_card"]), (3, 2))   # 7, 12, 13; the cards are on 12 and 13
        self.assertAlmostEqual(r["H4b"], 2 / 3)
        self.assertEqual(r["supported"], {"H4a": False, "H4b": True})

    def test_a_comment_by_the_review_user_that_is_not_a_card_is_not_a_card(self):
        self.assertFalse(mg.has_card(COMMENTS[7]))
        self.assertFalse(mg.has_card([comment("galvc-seat", "## GAL Review: pretending")]))
        self.assertTrue(mg.has_card(COMMENTS[12]))

    def test_exploratory_counts_by_hand(self):
        x = self.result["exploratory"]
        self.assertEqual((x["first_parent_entries"], x["merge_commits"], x["direct_commits_to_main"]), (5, 3, 2))
        self.assertEqual(x["merge_commits_naming_a_pr"], 2)    # "Merge branch t3" names none
        self.assertEqual((x["prs_in_merges"], x["prs_in_merges_with_card"]), (2, 1))
        self.assertAlmostEqual(x["share_of_merges_naming_a_pr"], 2 / 3)
        self.assertAlmostEqual(x["share_of_merged_prs_with_card"], 0.5)

    def test_amended_measure_reads_the_first_merges_after_a_commit(self):
        first = run(self.tmp.name, "rev-list", "--first-parent", "--max-parents=0", "main").strip()
        r = mg.measure_after(self.gd, first, "main", 3, lambda n: COMMENTS[n])
        self.assertEqual((r["merges_read"], r["enough"]), (3, True))
        self.assertEqual(r["merges_naming_a_pr"], 2)                       # #12 and #7; "Merge branch t3" names none
        self.assertAlmostEqual(r["H4p"], 2 / 3)
        self.assertEqual((r["prs"], r["prs_with_card"]), (2, 1))
        self.assertAlmostEqual(r["H4q"], 0.5)
        self.assertEqual(r["supported_amended"], {"H4p": False, "H4q": True})

    def test_amended_measure_says_when_there_are_not_enough_merges_yet(self):
        first = run(self.tmp.name, "rev-list", "--first-parent", "--max-parents=0", "main").strip()
        r = mg.measure_after(self.gd, first, "main", 50, lambda n: COMMENTS[n])
        self.assertEqual((r["merges_read"], r["enough"]), (3, False))

    def test_pr_numbers_come_from_subjects_and_urls_only(self):
        self.assertEqual(mg.named_prs("fix (#12)", ""), {12})
        self.assertEqual(mg.named_prs("x", "see /pulls/7 and /pull/8"), {7, 8})
        self.assertEqual(mg.named_prs("GAP-18 evidence", "issue 5 and #99 in the body"), set())


if __name__ == "__main__":
    unittest.main()
