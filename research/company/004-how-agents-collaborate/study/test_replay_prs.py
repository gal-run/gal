#!/usr/bin/env python3
"""Tests for replay_prs.py with a stand-in for the forge: a small set of pull requests built here, a store in a temporary directory.

  python3 -I study/test_replay_prs.py          (from research/company/004-how-agents-collaborate)
"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replay_prs as rp  # noqa: E402


def user(login):
    return {"login": login}


PRS = [
    {"number": 7, "title": "Fix the thing\nsecond line", "body": "Why: it broke.\n\nWhat: a fix, with ünïcode and a --- line.\n---\nEnd.\n",
     "user": user("galvc-seat"), "created_at": "2026-12-19T10:00:00Z", "merged": True, "merged_at": "2026-12-19T12:00:00Z"},
    {"number": 9, "title": "Docs only", "body": "", "user": user("galvc-seat"), "created_at": "2026-12-19T13:00:00Z",
     "merged": True, "merged_at": "2026-12-19T14:00:00Z"},
    {"number": 8, "title": "Not merged", "body": "closed", "user": user("galvc-seat"), "created_at": "2026-12-19T11:00:00Z",
     "merged": False, "merged_at": None},
]
COMMENTS = {7: [{"id": 100, "user": user("galvc-review"), "body": "## GAL Review: scored review of #7\n\nSCORE: 80/100\n", "created_at": "2026-12-19T10:30:00Z"},
                {"id": 101, "user": user("shay"), "body": "   ", "created_at": "2026-12-19T10:31:00Z"},
                {"id": 102, "user": user("shay"), "body": "ok\n\nLGTM", "created_at": "2026-12-19T10:40:00Z"}],
            9: []}
REVIEWS = {7: [{"id": 5, "user": user("galvc-review"), "body": "Approved with a note.", "submitted_at": "2026-12-19T10:45:00Z"},
               {"id": 6, "user": user("shay"), "body": "", "submitted_at": "2026-12-19T10:46:00Z"}], 9: []}
COMMITS = {7: [{"sha": "a" * 40, "commit": {"message": "fix: the thing\n\nBody of the commit.", "author": {"name": "GAL Build", "email": "build@example.org", "date": "2026-12-19T09:00:00Z"}},
                "author": None},
               {"sha": "b" * 40, "commit": {"message": "test: the thing", "author": {"date": "2026-12-19T09:30:00Z"}}, "author": user("galvc-seat")}],
           9: [{"sha": "c" * 40, "commit": {"message": "docs: words", "author": {"date": "2026-12-19T12:30:00Z"}}, "author": user("galvc-seat")}]}


class FakeForge:
    def merged_prs(self, n):
        return sorted([p for p in PRS if p["merged"]], key=lambda p: p["merged_at"], reverse=True)[:n]

    def comments(self, n):
        return COMMENTS[n]

    def reviews(self, n):
        return REVIEWS[n]

    def commits(self, n):
        return COMMITS[n]


class Replay(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = os.path.join(self.tmp.name, "store")

    def test_a_faithful_store_scores_one_and_counts_by_hand(self):
        r = rp.run(FakeForge(), self.store, 100)
        self.assertEqual(r["prs"], 2)                                 # the unmerged one is left out
        # messages: PR 7: cover + 2 patches + 2 comments with text + 1 review with text = 6; PR 9: cover + 1 patch = 2
        self.assertEqual((r["messages"], r["messages_read_back"]), (8, 8))
        # units: PR 7: description + 2 comments + 1 review = 4; PR 9: description (empty) = 1
        self.assertEqual((r["units"], r["found"]), (5, 5))
        self.assertEqual(r["H6a"], 1.0)
        self.assertEqual(r["supported"]["H6a"], True)
        self.assertGreater(r["H6b_ratio"], 0)

    def test_every_message_is_a_reply_to_its_series_cover_letter(self):
        rp.run(FakeForge(), self.store, 100)
        msgs = rp.read_store(self.store)
        self.assertIsNone(msgs[rp.mid("cover", 7)][0])
        self.assertEqual(msgs[rp.mid("c", 7, 100)][0], rp.mid("cover", 7))
        self.assertEqual(msgs[rp.mid("patch", 7, 2)][0], rp.mid("cover", 7))
        self.assertEqual(msgs[rp.mid("r", 7, 5)][0], rp.mid("cover", 7))
        self.assertNotIn(rp.mid("c", 7, 101), msgs)                   # a comment with no text is not a message

    def test_a_commit_keeps_the_author_git_recorded_when_the_forge_has_no_account_for_it(self):
        rp.run(FakeForge(), self.store, 100)
        commit = subprocess.run(["git", "-C", self.store, "log", "--format=%H"], capture_output=True, text=True, check=True).stdout.split()
        senders = [subprocess.run(["git", "-C", self.store, "show", f"{c}:m"], capture_output=True, text=True, check=True).stdout
                   for c in commit]
        patch1 = next(t for t in senders if "Message-ID: " + rp.mid("patch", 7, 1) in t)
        self.assertIn("From: GAL Build <build@example.org>", patch1)
        self.assertNotIn("From: unknown", "".join(t for t in senders if "[PATCH 1/2]" in t))

    def test_the_text_survives_byte_for_byte(self):
        rp.run(FakeForge(), self.store, 100)
        msgs = rp.read_store(self.store)
        self.assertEqual(msgs[rp.mid("cover", 7)][1], PRS[0]["body"].rstrip("\n"))
        self.assertEqual(msgs[rp.mid("c", 7, 102)][1], "ok\n\nLGTM")

    def test_a_lost_comment_is_found_missing(self):
        prs = FakeForge().merged_prs(100)
        rp.run(FakeForge(), self.store, 100)
        stored = rp.read_store(self.store)
        del stored[rp.mid("c", 7, 100)]
        f = rp.fidelity(prs, COMMENTS, REVIEWS, stored)
        self.assertEqual((f["units"], f["found"]), (5, 4))

    def test_a_comment_threaded_under_the_wrong_series_is_not_found(self):
        prs = FakeForge().merged_prs(100)
        rp.run(FakeForge(), self.store, 100)
        stored = rp.read_store(self.store)
        body = stored[rp.mid("c", 7, 102)][1]
        stored[rp.mid("c", 7, 102)] = (rp.mid("cover", 9), body)
        f = rp.fidelity(prs, COMMENTS, REVIEWS, stored)
        self.assertEqual((f["units"], f["found"]), (5, 4))

    def test_an_altered_comment_is_not_found(self):
        prs = FakeForge().merged_prs(100)
        rp.run(FakeForge(), self.store, 100)
        stored = rp.read_store(self.store)
        stored[rp.mid("c", 7, 102)] = (rp.mid("cover", 7), "ok\n\nLGTM!")
        f = rp.fidelity(prs, COMMENTS, REVIEWS, stored)
        self.assertEqual((f["units"], f["found"]), (5, 4))

    def test_the_store_is_a_git_repository_with_one_commit_for_each_message(self):
        r = rp.run(FakeForge(), self.store, 100)
        count = int(subprocess.run(["git", "-C", self.store, "rev-list", "--count", "master"], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(count, r["messages"])


if __name__ == "__main__":
    unittest.main()
