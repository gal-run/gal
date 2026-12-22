#!/usr/bin/env python3
"""Tests for measure_kernel.py on a small repository built here at run time (nothing is kept).

  python3 -I study/test_measure_kernel.py          (from research/company/004-how-agents-collaborate)

The repository has three release tags (v1.0, v1.1, v1.2), two release-candidate tags and a known set of commits, so each count
the script makes can be checked by hand.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure_kernel as mk  # noqa: E402


class Repo:
    def __init__(self, path):
        self.path = path
        self.env = dict(os.environ, GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="t@example.org", GIT_COMMITTER_NAME="Test",
                        GIT_COMMITTER_EMAIL="t@example.org", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")
        self.git("init", "-q", "-b", "main")
        self.n = 0

    def git(self, *args, date=None):
        env = dict(self.env)
        if date:
            env["GIT_COMMITTER_DATE"] = env["GIT_AUTHOR_DATE"] = date
        return subprocess.run(["git", "-C", self.path, *args], env=env, capture_output=True, text=True, check=True).stdout

    def commit(self, message, date="2026-01-02T12:00:00+00:00"):
        self.n += 1
        with open(os.path.join(self.path, "f.txt"), "a", encoding="utf-8") as f:
            f.write(f"{self.n}\n")
        self.git("add", "f.txt")
        self.git("commit", "-q", "-m", message, date=date)

    def merge_topic(self, name, messages, merge_date):
        self.git("checkout", "-q", "-b", name)
        for m in messages:
            self.commit(m, date="2026-01-01T00:00:00+00:00")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", f"Merge {name}", name, date=merge_date)

    def tag(self, name, date):
        self.git("tag", "-a", "-m", name, name, date=date)


def build_signed(path):
    """Cycle v2.0..v2.1: a merge of a signed tag, a merge of an unsigned annotated tag, a merge of a plain branch, and a merge of
    an unsigned tag into a signed merge commit (gpgsig only)."""
    r = Repo(path)
    key = os.path.join(path, "..", os.path.basename(path) + ".key")
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", key], check=True, capture_output=True)
    r.git("config", "gpg.format", "ssh")
    r.git("config", "user.signingkey", key + ".pub")
    r.commit("base", date="2025-12-31T00:00:00+00:00")
    r.tag("v2.0", "2026-01-01T00:00:00+00:00")

    def topic(name, msg):
        r.git("checkout", "-q", "-b", name)
        r.commit(msg, date="2026-01-01T00:00:00+00:00")
        r.git("checkout", "-q", "main")

    topic("s1", "a\n\nSigned-off-by: A <a@x.org>\nCc: Stable <stable@vger.kernel.org>\nFixes: 123456789abc (\"x\")\n")
    r.git("tag", "-s", "-m", "pull s1", "pull-s1", "s1", date="2026-01-03T00:00:00+00:00")
    r.git("merge", "-q", "--no-ff", "-m", "Merge tag 'pull-s1'", "pull-s1", date="2026-01-04T00:00:00+00:00")
    topic("s2", "b\n\nCc: stable@kernel.org\n")
    r.git("tag", "-a", "-m", "pull s2", "pull-s2", "s2", date="2026-01-05T00:00:00+00:00")
    r.git("merge", "-q", "--no-ff", "-m", "Merge tag 'pull-s2'", "pull-s2", date="2026-01-06T00:00:00+00:00")
    topic("s3", "c\n\nCc: Someone <someone@x.org>\n")
    r.git("merge", "-q", "--no-ff", "-m", "Merge branch s3", "s3", date="2026-01-07T00:00:00+00:00")
    topic("s4", "d\n")
    r.git("tag", "-a", "-m", "pull s4", "pull-s4", "s4", date="2026-01-08T00:00:00+00:00")
    r.git("merge", "-q", "--no-ff", "-S", "-m", "Merge tag 'pull-s4' (merge signed, tag not)", "pull-s4", date="2026-01-09T00:00:00+00:00")
    r.tag("v2.0-rc1", "2026-01-14T00:00:00+00:00")
    r.tag("v2.1", "2026-01-25T00:00:00+00:00")
    return r


def build(path):
    r = Repo(path)
    r.commit("base", date="2025-12-31T00:00:00+00:00")
    r.tag("v1.0", "2026-01-01T00:00:00+00:00")
    # cycle A: three merges (two in the window, one after rc1), five commits
    r.merge_topic("a1", ["a\n\nbody\n\nSigned-off-by: Alice <alice@x.org>\nSigned-off-by: Bob <bob@x.org>\n"
                         "Reviewed-by: Carol <carol@x.org>\nLink: https://lore.kernel.org/r/1@x.org\n"],
                  "2026-01-05T00:00:00+00:00")
    r.merge_topic("a2", ["b\n\nSigned-off-by: Alice <alice@x.org>\n",
                         "c\n\nSigned-off-by: Alice <alice@x.org>\nSigned-off-by: ALICE <ALICE@X.ORG>\n"
                         "Tested-by: Dan <dan@x.org>\nLink: https://lkml.kernel.org/r/2@x.org\n",
                         "e\n\nReviewed-by: Eve <eve@x.org> is mentioned in the body, not as a trailer.\n\nJust text.\n"],
                  "2026-01-10T00:00:00+00:00")
    r.tag("v1.1-rc1", "2026-01-14T00:00:00+00:00")
    r.merge_topic("a3", ["d\n\nSigned-off-by: Alice <alice@x.org>\nSigned-off-by: Bob <bob@x.org>\n"
                         "Acked-by: Fay <fay@x.org>\nLink: https://example.com/not-the-list\n"],
                  "2026-01-20T00:00:00+00:00")
    r.tag("v1.1", "2026-01-25T00:00:00+00:00")
    # cycle B: two merges before rc1, two commits that all carry the records
    full = ("Signed-off-by: Alice <alice@x.org>\nSigned-off-by: Bob <bob@x.org>\nReviewed-by: Carol <carol@x.org>\n"
            "Link: https://lore.kernel.org/r/{}@x.org\n")
    r.merge_topic("b1", ["f\n\n" + full.format(3)], "2026-02-03T00:00:00+00:00")
    r.merge_topic("b2", ["g\n\n" + full.format(4)], "2026-02-08T00:00:00+00:00")
    r.tag("v1.2-rc1", "2026-02-12T00:00:00+00:00")
    r.tag("v1.2", "2026-02-22T00:00:00+00:00")
    return r


@unittest.skipUnless(shutil.which("ssh-keygen"), "needs ssh-keygen to sign a tag")
class SignedMerges(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = os.path.join(cls.tmp.name, "repo")
        os.makedirs(cls.dir)
        cls.repo = build_signed(cls.dir)
        cls.gd = os.path.join(cls.dir, ".git")
        cls.c = mk.cycle(cls.gd, "v2.0", "v2.1")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_only_a_merge_of_a_signed_tag_counts(self):
        # four merges: signed tag (yes), unsigned tag (no), plain branch (no), unsigned tag in a signed merge commit (no)
        self.assertEqual((self.c["first_parent_merges"], self.c["signed_tag_merges"]), (4, 1))
        self.assertAlmostEqual(self.c["H8"], 0.25)

    def test_the_stable_path_marks(self):
        self.assertEqual(self.c["non_merge_commits"], 4)
        self.assertEqual(self.c["with_cc_stable"], 2)          # stable@vger.kernel.org in a name-and-address form; bare stable@kernel.org
        self.assertEqual(self.c["with_fixes"], 1)
        self.assertAlmostEqual(self.c["H9_cc_stable"], 0.5)

    def test_the_verdict_for_amendment_2(self):
        self.assertEqual(mk.verdict([self.c], mk.AMENDED2), {"H8": False})


class MeasureKernel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = build(cls.tmp.name)
        cls.gd = os.path.join(cls.tmp.name, ".git")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_release_tags_are_the_plain_vX_Y_tags_in_order(self):
        self.assertEqual(mk.release_tags(self.gd), ["v1.0", "v1.1", "v1.2"])

    def test_cycle_a_counts_by_hand(self):
        c = mk.cycle(self.gd, "v1.0", "v1.1")
        self.assertEqual(c["non_merge_commits"], 5)
        self.assertEqual(c["two_or_more_signoffs"], 2)       # a and d; c's second sign-off is the same address in capitals
        self.assertEqual(c["with_review_trailer"], 3)        # Reviewed-by, Tested-by, Acked-by; not the body mention in e
        self.assertEqual(c["with_lore_link"], 1)             # a; d links elsewhere
        self.assertEqual(c["with_lkml_alias_link"], 1)       # c
        self.assertEqual((c["first_parent_merges"], c["merges_in_window"]), (3, 2))
        self.assertAlmostEqual(c["H1a"], 0.4)
        self.assertAlmostEqual(c["H1b"], 0.6)
        self.assertAlmostEqual(c["H2"], 0.2)
        self.assertAlmostEqual(c["H2_with_alias"], 0.4)
        self.assertAlmostEqual(c["H3"], 2 / 3)

    def test_exploratory_counts_by_hand(self):
        x = mk.cycle(self.gd, "v1.0", "v1.1")["exploratory"]
        self.assertEqual(dict(x["link_hosts_top12"]), {"lore.kernel.org": 1, "lkml.kernel.org": 1, "example.com": 1})
        self.assertEqual((x["commits_via_window_merges"], x["commits_via_later_merges"], x["commits_not_via_a_merge"]), (4, 1, 0))

    def test_exploratory_counts_never_change_the_verdict(self):
        a, b = mk.cycle(self.gd, "v1.0", "v1.1"), mk.cycle(self.gd, "v1.1", "v1.2")
        self.assertEqual(mk.verdict([a, b]), {"H1a": False, "H1b": True, "H2": False, "H3": False})

    def test_amended_measures_by_hand(self):
        a, b = mk.cycle(self.gd, "v1.0", "v1.1"), mk.cycle(self.gd, "v1.1", "v1.2")
        self.assertEqual(a["with_archive_link"], 2)                 # the lore link (a) and the lkml alias (c); not example.com
        self.assertAlmostEqual(a["H2p"], 0.4)
        self.assertAlmostEqual(a["H3p"], 4 / 5)                     # four of five commits arrive through the two merges in the window
        self.assertEqual((b["H2p"], b["H3p"]), (1.0, 1.0))
        self.assertEqual(mk.verdict([a, b], mk.AMENDED), {"H2p": False, "H3p": True})
        self.assertEqual(mk.verdict([b], mk.AMENDED), {"H2p": True, "H3p": True})

    def test_the_msgid_address_counts_as_the_archive(self):
        self.assertEqual(mk.link_kind("https://patch.msgid.link/20260101-abc@x.org"), "msgid-alias")

    def test_skip_leaves_out_the_most_recent_cycles(self):
        out = os.path.join(self.tmp.name, "skip.json")
        done = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure_kernel.py"),
                               self.gd, out, "--cycles", "1", "--skip", "1"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(out, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual([(c["from"], c["to"]) for c in data["cycles"]], [("v1.0", "v1.1")])

    def test_cycle_b_counts_by_hand(self):
        c = mk.cycle(self.gd, "v1.1", "v1.2")
        self.assertEqual((c["non_merge_commits"], c["first_parent_merges"], c["merges_in_window"]), (2, 2, 2))
        self.assertEqual((c["H1a"], c["H1b"], c["H2"], c["H3"]), (1.0, 1.0, 1.0, 1.0))

    def test_verdict_needs_every_cycle_to_reach_each_threshold(self):
        a, b = mk.cycle(self.gd, "v1.0", "v1.1"), mk.cycle(self.gd, "v1.1", "v1.2")
        self.assertEqual(mk.verdict([b]), {"H1a": True, "H1b": True, "H2": True, "H3": True})
        self.assertEqual(mk.verdict([a, b]), {"H1a": False, "H1b": True, "H2": False, "H3": False})

    def test_command_line_writes_the_data_file(self):
        out = os.path.join(self.tmp.name, "out.json")
        done = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "measure_kernel.py"),
                               self.gd, out, "--cycles", "2"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(out, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual([c["to"] for c in data["cycles"]], ["v1.1", "v1.2"])
        self.assertEqual(data["thresholds"], {"H1a": 0.9, "H1b": 0.4, "H2": 0.5, "H3": 0.85})

    def test_identity_ignores_case_and_name(self):
        self.assertEqual(mk.identity("Alice <ALICE@X.org>"), mk.identity("A. Lice <alice@x.org>"))

    def test_link_kinds(self):
        self.assertEqual(mk.link_kind("https://lore.kernel.org/r/abc"), "lore")
        self.assertEqual(mk.link_kind("https://lkml.kernel.org/r/abc"), "lkml-alias")
        self.assertIsNone(mk.link_kind("https://example.com/lore.kernel.org"))


if __name__ == "__main__":
    unittest.main()
