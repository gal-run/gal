"""Tests of scripts/intake_series.py. Run: python3 -I scripts/test_intake_series.py

The last class runs the real chain: git format-patch, the real intake (receive, release), the series assembler, and `git am` on the
exported files, and compares what comes out with what went in. A series that does not come back byte for byte in its trees is a defect
of the chain, not of the test.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_series as se  # noqa: E402
import intake_store as st  # noqa: E402

NOW = 1_800_000_000
BASE = "c" * 40


def raw(mid, subject, body="", reply=None, sender="Ann <ann@example.org>"):
    head = f"Message-ID: <{mid}>\nFrom: {sender}\nDate: Sun, 20 Dec 2026 12:00:00 +0000\nSubject: {subject}\n"
    if reply:
        head += f"In-Reply-To: <{reply}>\n"
    return (head + "MIME-Version: 1.0\nContent-Type: text/plain; charset=utf-8\nContent-Transfer-Encoding: 8bit\n\n" + body).encode()


DIFF = "---\n a | 1 +\n\ndiff --git a/a b/a\n--- a/a\n+++ b/a\n@@ -1 +1,2 @@\n x\n+y\n"


def series_msgs(n=3, version=1, cover=True, deep=False, prefix="s", base=None, extra_cover=""):
    out, v = [], f" v{version}" if version > 1 else ""
    if cover:
        out.append(raw(f"{prefix}0@x", f"[PATCH{v} 0/{n}] the cover", f"Cover.\n{extra_cover}" + (f"\nbase-commit: {base}\n" if base else "")))
    for i in range(1, n + 1):
        parent = f"{prefix}{i - 1}@x" if deep and i > 1 else (f"{prefix}0@x" if cover else (f"{prefix}1@x" if i > 1 else None))
        out.append(raw(f"{prefix}{i}@x", f"[PATCH{v} {i}/{n}] change {i}", f"Change {i}.\n\n{DIFF}", reply=parent))
    return out


class Subjects(unittest.TestCase):
    def test_table(self):
        for subject, want in {
            "[PATCH] fix": (1, 1, 1), "[PATCH 2/5] x": (1, 2, 5), "[PATCH v3 0/4] cover": (3, 0, 4), "[PATCH net-next v2 1/2] x": (2, 1, 2),
            "[RFC PATCH 1/3] x": (1, 1, 3), "[PATCH RFC v12 3/3] x": (12, 3, 3), "[patch 1/2] lower": (1, 1, 2), "Re: [PATCH 2/2] reply": (1, 2, 2),
            "[RESEND PATCH v2] x": (2, 1, 1),
        }.items():
            with self.subTest(subject=subject):
                self.assertEqual(se.parse_subject(subject), want)

    def test_not_a_patch(self):
        for subject in ("hello", "[RFC] idea", "[PATCHED] no", "PATCH 1/2 without brackets", "[" + "x" * 300 + " PATCH]", ""):
            with self.subTest(subject=subject):
                self.assertIsNone(se.parse_subject(subject))


class Assemble(unittest.TestCase):
    def one(self, msgs):
        out = se.assemble(msgs)
        self.assertEqual(len(out), 1, out)
        return out[0]

    def test_complete_with_cover_in_any_list_order(self):
        msgs = series_msgs(3, base="a" * 40)
        s = self.one(list(reversed(msgs)))
        self.assertTrue(s["complete"], s["problems"])
        self.assertEqual([p["index"] for p in s["patches"]], [1, 2, 3])
        self.assertEqual((s["total"], s["version"], s["cover"], s["base_commit"]), (3, 1, "<s0@x>", "a" * 40))
        self.assertEqual(s["digest"], self.one(msgs)["digest"])

    def test_digest_binds_the_bytes_and_their_order(self):
        msgs = series_msgs(2)
        changed = list(msgs)
        changed[1] = changed[1].replace(b"change 1", b"change 9")
        self.assertNotEqual(self.one(msgs)["digest"], self.one(changed)["digest"])

    def test_deep_thread_is_one_series(self):
        s = self.one(series_msgs(4, deep=True))
        self.assertTrue(s["complete"], s["problems"])

    def test_single_patch_without_cover(self):
        s = self.one([raw("p@x", "[PATCH] fix", DIFF)])
        self.assertTrue(s["complete"])
        self.assertEqual((s["total"], s["cover"]), (1, None))

    def test_no_cover_for_a_longer_series_is_still_complete(self):
        s = self.one(series_msgs(3, cover=False))
        self.assertTrue(s["complete"], s["problems"])
        self.assertIsNone(s["cover"])

    def test_replies_are_the_thread_not_the_series(self):
        msgs = series_msgs(2) + [raw("r1@x", "Re: [PATCH 1/2] change 1", "Looks good.\n\nReviewed-by: Maya\n", reply="s1@x", sender="Maya <maya@example.org>")]
        s = self.one(msgs)
        self.assertEqual(s["thread"], ["<r1@x>"])
        self.assertEqual(len(s["patches"]), 2)

    def test_a_reply_that_carries_a_diff_is_still_a_reply(self):
        msgs = series_msgs(2) + [raw("fix@x", "Re: [PATCH 1/2] change 1", f"Try this instead:\n\n{DIFF}", reply="s1@x", sender="Maya <maya@example.org>"),
                                 raw("fw@x", "Fwd: [PATCH 2/2] change 2", DIFF, reply="s2@x")]
        s = self.one(msgs)
        self.assertTrue(s["complete"], s["problems"])
        self.assertEqual(sorted(s["thread"]), ["<fix@x>", "<fw@x>"])

    def test_a_numbered_message_without_a_diff_is_not_a_patch(self):
        msgs = series_msgs(2)
        msgs[2] = raw("s2@x", "[PATCH 2/2] change 2", "I forgot to attach the change.\n", reply="s0@x")
        s = self.one(msgs)
        self.assertFalse(s["complete"])
        self.assertIn("missing patches: [2]", s["problems"])

    def test_missing_patch(self):
        msgs = [m for m in series_msgs(3) if b"Message-ID: <s2@x>" not in m]
        s = self.one(msgs)
        self.assertFalse(s["complete"])
        self.assertIn("missing patches: [2]", s["problems"])

    def test_duplicate_index(self):
        msgs = series_msgs(2) + [raw("dup@x", "[PATCH 2/2] change 2 again", DIFF, reply="s0@x")]
        s = self.one(msgs)
        self.assertFalse(s["complete"])
        self.assertTrue(any("patch 2 appears 2 times" in p for p in s["problems"]), s["problems"])

    def test_inconsistent_totals(self):
        msgs = series_msgs(3)
        msgs[2] = msgs[2].replace(b"[PATCH 2/3]", b"[PATCH 2/4]")
        s = self.one(msgs)
        self.assertFalse(s["complete"])
        self.assertTrue(any("different totals" in p for p in s["problems"]))

    def test_v1_and_v2_in_one_thread_are_two_series(self):
        v1 = series_msgs(2, prefix="a")
        review = raw("rev@x", "Re: [PATCH 1/2] change 1", "Please change.\n", reply="a1@x", sender="Maya <maya@example.org>")
        v2 = series_msgs(2, version=2, prefix="b")
        v2[0] = v2[0].replace(b"Message-ID: <b0@x>\n", b"Message-ID: <b0@x>\nIn-Reply-To: <rev@x>\n")
        out = sorted(se.assemble(v1 + [review] + v2), key=lambda s: s["version"])
        self.assertEqual([s["version"] for s in out], [1, 2])
        self.assertTrue(all(s["complete"] for s in out), [s["problems"] for s in out])

    def test_each_version_of_one_thread_is_selected_by_its_own_messages(self):
        v1, v2 = series_msgs(2, prefix="a"), series_msgs(2, version=2, prefix="b")
        v2[0] = v2[0].replace(b"Message-ID: <b0@x>\n", b"Message-ID: <b0@x>\nIn-Reply-To: <a0@x>\n")      # as sending-a-patch.md asks
        out = se.assemble(v1 + v2 + [raw("rev@x", "Re: [PATCH v2 1/2] change 1", "Good.\n", reply="b1@x")])
        for msgid, version in (("<a0@x>", 1), ("<a2@x>", 1), ("<b0@x>", 2), ("<b1@x>", 2)):
            with self.subTest(msgid=msgid):
                self.assertEqual(se.select(out, msgid)["version"], version)
        with self.assertRaises(SystemExit) as caught:
            se.select(out, "<rev@x>")                                                                        # a reply could mean either
        self.assertIn("more than one series", str(caught.exception))

    def test_a_series_is_selected_by_a_reply_or_by_the_question_it_answers(self):
        question = raw("q@x", "How about this?", "A question.\n")
        out = se.assemble([question, raw("p@x", "[PATCH] an answer", DIFF, reply="q@x"), raw("r@x", "Re: [PATCH] an answer", "Good.\n", reply="p@x")])
        for msgid in ("<q@x>", "<p@x>", "<r@x>"):
            with self.subTest(msgid=msgid):
                self.assertEqual(se.select(out, msgid)["patches"][0]["msgid"], "<p@x>")

    def test_too_many_patches_is_bounded_and_refused(self):
        s = self.one([raw("big@x", "[PATCH 1/9999] x", DIFF)])
        self.assertFalse(s["complete"])
        self.assertTrue(any("more than" in p for p in s["problems"]))
        self.assertLessEqual(len(s["problems"][-1]), 400)

    def test_zero_patches_is_not_complete(self):
        for subject in ("[PATCH 0/0] nothing", "[PATCH 0/3] only a cover"):
            with self.subTest(subject=subject):
                self.assertFalse(self.one([raw("c@x", subject, "Cover.\n")])["complete"])

    def test_prerequisites_and_conflicting_bases(self):
        s = self.one(series_msgs(2, extra_cover="prerequisite-patch-id: 0123abc\n"))
        self.assertFalse(s["complete"])
        a = series_msgs(2, base="a" * 40)
        a[1] = a[1].replace(b"Change 1.\n", b"Change 1.\nbase-commit: " + b"b" * 40 + b"\n")
        s = self.one(a)
        self.assertFalse(s["complete"])
        self.assertIsNone(s["base_commit"])

    def test_loops_and_missing_ids_do_not_hang_or_crash(self):
        looped = [raw("l1@x", "[PATCH 1/2] a", DIFF, reply="l2@x"), raw("l2@x", "[PATCH 2/2] b", DIFF, reply="l1@x"),
                  raw("self@x", "[PATCH] c", DIFF, reply="self@x"), b"Subject: [PATCH] no id\n\n" + DIFF.encode(), b"\xff\xfe garbage", b""]
        out = se.assemble(looped)
        self.assertEqual(len(out), 2)

    def test_mboxrd_quotes_from_lines_once_more(self):
        out = se.mboxrd(b"Message-ID: <q@x>\n\nFrom here\n>From there\n>>From far\nplain\n")
        self.assertTrue(out.startswith(b"From "))
        self.assertIn(b"\n>From here\n>>From there\n>>>From far\nplain\n", out)
        self.assertEqual(out.count(b"\nFrom "), 0)


class Export(unittest.TestCase):
    def test_an_incomplete_series_is_not_exported_and_nothing_is_created(self):
        from email.message import EmailMessage
        with tempfile.TemporaryDirectory() as tmp:
            store = st.Store(os.path.join(tmp, "store"), {"Maya": "maya@example.org"})
            for i in (1, 3):   # patch 2 never arrives
                m = EmailMessage()
                m["Message-ID"], m["From"], m["Subject"], m["Date"] = f"<p{i}@x>", "Ann <ann@example.org>", f"[PATCH {i}/3] change {i}", "Sun, 20 Dec 2026 12:00:00 +0000"
                if i == 3:
                    m["In-Reply-To"] = "<p1@x>"
                m.set_content(f"Change {i}.\n\n{DIFF}")
                self.assertEqual(store.receive(m.as_bytes(), NOW + i).status, "held")
                self.assertEqual(store.release(f"<p{i}@x>", "Maya", NOW + 10 + i).status, "released")
            found = se.assemble(se.raw_messages(os.path.join(tmp, "store")))
            self.assertEqual(len(found), 1)
            self.assertFalse(found[0]["complete"])
            out = os.path.join(tmp, "out")
            with self.assertRaises(SystemExit) as caught:
                se.export(os.path.join(tmp, "store"), "<p1@x>", out)
            self.assertIn("missing patches: [2]", str(caught.exception))
            self.assertFalse(os.path.exists(out))

    def test_a_message_that_is_on_no_series_is_refused(self):
        with self.assertRaises(SystemExit):
            se.select(se.assemble(series_msgs(2)), "<nobody@x>")


class Cli(unittest.TestCase):
    def test_a_missing_store_is_not_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "nope")
            with self.assertRaises(SystemExit):
                se.raw_messages(root)
            self.assertFalse(os.path.exists(root))


GIT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0", "PATH": os.environ["PATH"], "HOME": os.devnull,
           "GIT_AUTHOR_NAME": "Zoë Örn", "GIT_AUTHOR_EMAIL": "zoe@example.org", "GIT_COMMITTER_NAME": "Zoë Örn", "GIT_COMMITTER_EMAIL": "zoe@example.org",
           "GIT_AUTHOR_DATE": "2026-12-20T10:00:00+0000", "GIT_COMMITTER_DATE": "2026-12-20T10:00:00+0000", "LC_ALL": "C.UTF-8"}


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def git(cwd, *args, data=None):
    p = subprocess.run(["git", "-C", cwd, *args], capture_output=True, env=GIT_ENV, input=data, timeout=60)
    if p.returncode:
        raise AssertionError(f"git {args[:2]} failed: {p.stderr.decode(errors='replace')[:400]}")
    return p.stdout


class RealChain(unittest.TestCase):
    """git format-patch -> the real intake -> the assembler -> git am, then trees and commit messages compared."""

    def build(self, repo, extra=()):
        git(repo, "init", "-q", "-b", "main")
        write(os.path.join(repo, "a.txt"), "one\ntwo\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "base")
        self.base = git(repo, "rev-parse", "HEAD").decode().strip()
        steps = [
            ("a.txt", "one\ntwo\nthree  \n", "Add a line with trailing spaces\n\nFrom time to time a body line starts with From.\n>From a quoted line too.\n\nSigned-off-by: Zoë Örn <zoe@example.org>\n"),
            ("ü-文件.txt", "héllo wörld — “quotes”\ttab\n", "Add a file with a non-ASCII name and text\n"),
            ("a.txt", "one\ntwo\nthree  \n" + "x" * 3000 + "\n", "Add a long line\n"),
        ]
        for name, text, message in steps + list(extra):
            write(os.path.join(repo, name), text)
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", message)
        self.head_tree = git(repo, "rev-parse", "HEAD^{tree}").decode().strip()
        self.messages = [git(repo, "log", "-1", "--format=%B", f"HEAD~{i}").decode() for i in reversed(range(len(steps) + len(extra)))]
        out = os.path.join(repo, "..", "patches")
        git(repo, "format-patch", "--cover-letter", "--thread=shallow", f"--base={self.base}", "-o", out, f"{self.base}..HEAD")
        return [read(os.path.join(out, f)) for f in sorted(os.listdir(out))]

    def test_series_round_trip_through_the_real_intake(self):
        self.round_trip()

    def test_crlf_content_round_trip(self):
        self.round_trip(extra=[("win.txt", "first\r\nsecond\r\n", "Add a file with CRLF line endings\n")])

    def round_trip(self, extra=()):
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "repo")
            os.makedirs(repo)
            mails = self.build(repo, extra)
            n = len(self.messages)
            store = st.Store(os.path.join(tmp, "store"), {"Maya": "maya@example.org"})
            for i, m in enumerate(mails):
                out = store.receive(m, NOW + i)
                self.assertEqual(out.status, "held", (i, out))
                mid = se.Msg(m).msgid
                self.assertEqual(store.release(mid, "Maya", NOW + 10 + i).status, "released", (i, mid))
            found = se.assemble(se.raw_messages(os.path.join(tmp, "store")))
            self.assertEqual(len(found), 1, found)
            s = found[0]
            self.assertTrue(s["complete"], s["problems"])
            self.assertEqual((s["total"], s["base_commit"]), (n, self.base))
            out_dir = os.path.join(tmp, "export")
            se.export(os.path.join(tmp, "store"), s["cover"], out_dir)
            self.assertEqual(sorted(os.listdir(out_dir)), [f"{i:04d}.mbox" for i in range(1, n + 1)] + ["series.json"])
            work = os.path.join(tmp, "work")
            git(tmp, "clone", "-q", repo, work)
            git(work, "checkout", "-q", "--detach", self.base)
            files = [os.path.join(out_dir, f"{i:04d}.mbox") for i in range(1, n + 1)]
            git(work, "-c", "core.hooksPath=/dev/null", "am", "--patch-format=mboxrd", "--keep-cr", *files)
            self.assertEqual(git(work, "rev-parse", "HEAD^{tree}").decode().strip(), self.head_tree, "the applied tree differs from the sent tree")
            applied = [git(work, "log", "-1", "--format=%B", f"HEAD~{i}").decode() for i in reversed(range(n))]
            self.assertEqual(applied, self.messages, "a commit message changed on the way")
            authors = git(work, "log", "--format=%an <%ae>", f"{self.base}..HEAD").decode().split("\n")[:n]
            self.assertEqual(authors, ["Zoë Örn <zoe@example.org>"] * n)



class ApplySeries(unittest.TestCase):
    """`apply`: the exported files on a clean repository at the series' base, hooks off, every refusal leaving the repository as it was."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.t = self.tmp.name
        self.repo = os.path.join(self.t, "repo")
        os.makedirs(self.repo)
        self.mails = RealChain.build(self, self.repo, ())
        self.store_root = os.path.join(self.t, "store")
        self.out = os.path.join(self.t, "export")
        self.release_and_export(self.mails, self.out)
        self.work = os.path.join(self.t, "work")
        git(self.t, "clone", "-q", self.repo, self.work)
        git(self.work, "checkout", "-q", "--detach", self.base)

    def tearDown(self):
        self.tmp.cleanup()

    def release_and_export(self, mails, out):
        store = st.Store(self.store_root, {"Maya": "maya@example.org"})
        for i, m in enumerate(mails):
            self.assertEqual(store.receive(m, NOW + i).status, "held")
            self.assertEqual(store.release(se.Msg(m).msgid, "Maya", NOW + 10 + i).status, "released")
        info = se.assemble(se.raw_messages(self.store_root))[0]
        se.export(self.store_root, info["cover"] or info["patches"][0]["msgid"], out)
        return info

    def head(self):
        return git(self.work, "rev-parse", "HEAD").decode().strip()

    def test_the_series_applies_and_the_tree_is_the_one_that_was_sent(self):
        info = se.apply_series(self.out, self.work)
        self.assertEqual((info["base"], info["commits"]), (self.base, 3))
        self.assertEqual(git(self.work, "rev-parse", "HEAD^{tree}").decode().strip(), self.head_tree)
        self.assertEqual(info["head"], self.head())
        self.assertIn("a.txt", info["paths"])
        self.assertEqual(git(self.work, "log", "-1", "--format=%cn <%ce>").decode().strip(), "gal patch list <list@gal.invalid>")
        self.assertEqual(git(self.work, "log", "-1", "--format=%an <%ae>").decode().strip(), "Zoë Örn <zoe@example.org>")
        self.assertEqual(git(self.work, "status", "--porcelain").decode(), "")

    def test_the_command_line(self):
        run = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "intake_series.py"), self.out, "apply", self.work],
                             capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": self.t})
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)["commits"], 3)

    def refused(self, text, clean=True):
        before = self.head()
        with self.assertRaises(SystemExit) as caught:
            se.apply_series(self.out, self.work)
        self.assertIn(text, str(caught.exception))
        self.assertEqual(self.head(), before, "a refusal leaves HEAD where it was")
        if clean:
            self.assertEqual(git(self.work, "status", "--porcelain").decode(), "", "a refusal leaves the repository clean")

    def test_a_repository_that_is_not_at_the_base_is_refused(self):
        with open(os.path.join(self.work, "other.txt"), "w") as fh:
            fh.write("x\n")
        git(self.work, "add", "-A")
        git(self.work, "commit", "-q", "-m", "moved on")
        self.refused("must rebase")

    def test_a_dirty_repository_is_refused(self):
        with open(os.path.join(self.work, "stray.txt"), "w") as fh:
            fh.write("x\n")
        self.refused("not clean", clean=False)
        self.assertTrue(os.path.exists(os.path.join(self.work, "stray.txt")), "the person's own file is not touched")

    def test_a_directory_that_is_not_exactly_the_export_is_refused(self):
        with open(os.path.join(self.out, "extra.txt"), "w") as fh:
            fh.write("x\n")
        self.refused("exactly series.json")

    def test_an_incomplete_series_record_is_refused(self):
        path = os.path.join(self.out, "series.json")
        info = json.load(open(path))
        info["complete"] = False
        json.dump(info, open(path, "w"))
        self.refused("not a complete series")

    def test_a_patch_that_does_not_apply_is_refused_and_leaves_nothing_behind(self):
        path = os.path.join(self.out, "0003.mbox")
        data = open(path, "rb").read()
        self.assertEqual(data.count(b"\n one\n"), 1)
        open(path, "wb").write(data.replace(b"\n one\n", b"\n ONE\n"))      # a context line that is not in the file
        self.refused("git am refused")

    def test_hooks_do_not_run(self):
        hooks = os.path.join(self.work, ".git", "hooks")
        os.makedirs(hooks, exist_ok=True)
        for name in ("applypatch-msg", "pre-applypatch", "post-applypatch", "post-commit", "commit-msg"):
            with open(os.path.join(hooks, name), "w") as fh:
                fh.write(f"#!/bin/sh\ntouch {os.path.join(self.t, 'hook-ran')}\nexit 0\n")
            os.chmod(os.path.join(hooks, name), 0o755)
        se.apply_series(self.out, self.work)
        self.assertFalse(os.path.exists(os.path.join(self.t, "hook-ran")), "a hook of the repository ran")

    def test_a_series_that_adds_a_symbolic_link_is_refused(self):
        os.symlink("a.txt", os.path.join(self.repo, "link"))
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "Add a link\n\nA link to a file.\n")
        out = os.path.join(self.t, "format")
        git(self.repo, "format-patch", "--thread=shallow", f"--base={self.base_of_link}" if hasattr(self, "base_of_link") else f"--base={self.head_oid()}~1", "-o", out, "-1")
        mails = [read(os.path.join(out, f)) for f in sorted(os.listdir(out))]
        shutil.rmtree(self.store_root)
        os.makedirs(self.store_root)
        link_out = os.path.join(self.t, "export-link")
        self.release_and_export(mails, link_out)
        work = os.path.join(self.t, "work-link")
        git(self.t, "clone", "-q", self.repo, work)
        git(work, "checkout", "-q", "--detach", git(self.repo, "rev-parse", "HEAD~1").decode().strip())
        before = git(work, "rev-parse", "HEAD").decode().strip()
        with self.assertRaises(SystemExit) as caught:
            se.apply_series(link_out, work)
        self.assertIn("symbolic link", str(caught.exception))
        self.assertEqual(git(work, "rev-parse", "HEAD").decode().strip(), before)
        self.assertFalse(os.path.lexists(os.path.join(work, "link")))

    def head_oid(self):
        return git(self.repo, "rev-parse", "HEAD").decode().strip()

if __name__ == "__main__":
    unittest.main()
