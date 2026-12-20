"""Tests of scripts/intake_poll.py. Run: python3 -I scripts/test_intake_poll.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from email.message import EmailMessage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_message as im  # noqa: E402
import intake_poll as ip  # noqa: E402
import intake_store as st  # noqa: E402

NOW = 1_800_000_000


def mail(mid, subject="[PATCH] fix", body="Fix a typo.\n"):
    m = EmailMessage()
    m["Message-ID"], m["From"], m["Subject"], m["Date"] = mid, "Ann <ann@example.org>", subject, "Sun, 20 Dec 2026 12:00:00 +0000"
    m.set_content(body)
    return m.as_bytes()


class PollCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.maildir = os.path.join(self.tmp.name, "mail")
        for sub in ("tmp", "new"):
            os.makedirs(os.path.join(self.maildir, sub))
        self.store = st.Store(os.path.join(self.tmp.name, "store"), {"Maya": "maya@example.org"})

    def put(self, name, raw, sub="new"):
        path = os.path.join(self.maildir, sub, name)
        with open(path, "wb") as fh:
            fh.write(raw)
        return path

    def log(self):
        with open(os.path.join(self.maildir, "log.jsonl"), encoding="utf-8") as fh:
            return [json.loads(line) for line in fh]


class Poll(PollCase):
    def test_good_mail_is_held_and_moved_and_junk_is_dropped_and_moved(self):
        self.put("1", mail("<a@x.org>"))
        self.put("2", mail("<b@x.org>"))
        self.put("3", b"junk")
        counts = ip.poll(self.store, self.maildir, NOW)
        self.assertEqual(counts, {"held": 2, "dropped": 1})
        self.assertEqual(sorted(os.listdir(os.path.join(self.maildir, "done"))), ["1", "2"])
        self.assertEqual(os.listdir(os.path.join(self.maildir, "dropped")), ["3"])
        self.assertEqual(os.listdir(os.path.join(self.maildir, "new")), [])
        self.assertEqual(sorted(self.store.held_ids()), ["<a@x.org>", "<b@x.org>"])

    def test_a_moved_file_is_the_original_byte_for_byte_and_nothing_is_deleted(self):
        raw = mail("<a@x.org>")
        self.put("1", raw)
        ip.poll(self.store, self.maildir, NOW)
        with open(os.path.join(self.maildir, "done", "1"), "rb") as fh:
            self.assertEqual(fh.read(), raw)

    def test_the_log_names_the_outcome_and_never_the_text(self):
        self.put("1", mail("<a@x.org>", subject="SECRET-SUBJECT", body="SECRET-BODY\n"))
        self.put("2", b"junk")
        ip.poll(self.store, self.maildir, NOW)
        text = open(os.path.join(self.maildir, "log.jsonl"), encoding="utf-8").read()
        for leak in ("SECRET", "ann@example.org", "<a@x.org>", '"1"', '"2"'):
            self.assertNotIn(leak, text)
        self.assertEqual([(r["status"], r["reason"]) for r in self.log()], [("held", ""), ("dropped", "no-message-id")])

    def test_a_duplicate_is_done_not_dropped_and_a_second_run_finds_nothing(self):
        self.put("1", mail("<a@x.org>"))
        self.put("2", mail("<a@x.org>"))
        self.assertEqual(ip.poll(self.store, self.maildir, NOW), {"held": 1, "duplicate": 1})
        self.assertEqual(sorted(os.listdir(os.path.join(self.maildir, "done"))), ["1", "2"])
        self.assertEqual(ip.poll(self.store, self.maildir, NOW + 1), {})

    def test_tmp_is_never_read(self):
        self.put("half", mail("<a@x.org>")[:20], sub="tmp")
        self.assertEqual(ip.poll(self.store, self.maildir, NOW), {})
        self.assertEqual(os.listdir(os.path.join(self.maildir, "tmp")), ["half"])

    def test_a_symbolic_link_is_not_followed(self):
        outside = os.path.join(self.tmp.name, "outside.eml")
        with open(outside, "wb") as fh:
            fh.write(mail("<link@x.org>"))
        os.symlink(outside, os.path.join(self.maildir, "new", "link"))
        self.assertEqual(ip.poll(self.store, self.maildir, NOW), {"dropped": 1})
        self.assertEqual(self.store.held_ids(), [])
        self.assertTrue(os.path.exists(outside))
        self.assertEqual(self.log()[0]["reason"], "not-a-file")

    def test_a_file_over_the_limit_is_dropped_without_reading_all_of_it(self):
        self.put("big", b"x" * (im.LIMITS["bytes"] + 5000))
        self.assertEqual(ip.poll(self.store, self.maildir, NOW), {"dropped": 1})
        self.assertEqual(self.log()[0]["reason"], "too-big")

    def test_a_file_is_read_only_as_far_as_the_limit(self):
        from unittest import mock
        self.put("big", b"x" * (im.LIMITS["bytes"] + 5000))
        real_open, asked = open, []

        class Spy:
            def __init__(self, fh):
                self.fh = fh

            def read(self, n=-1):
                asked.append(n)
                return self.fh.read(n)

            def __enter__(self):
                self.fh.__enter__()
                return self

            def __exit__(self, *a):
                return self.fh.__exit__(*a)

        def spy_open(path, mode="r", *a, **k):
            fh = real_open(path, mode, *a, **k)
            return Spy(fh) if mode == "rb" and str(path).startswith(self.maildir) else fh
        with mock.patch("builtins.open", spy_open):
            ip.poll(self.store, self.maildir, NOW)
        self.assertEqual(asked, [im.LIMITS["bytes"] + 1])

    def test_the_limit_on_how_many_files_one_run_takes(self):
        for i in range(5):
            self.put(f"{i}", mail(f"<m{i}@x.org>"))
        self.assertEqual(ip.poll(self.store, self.maildir, NOW, limit=2), {"held": 2})
        self.assertEqual(sorted(os.listdir(os.path.join(self.maildir, "new"))), ["2", "3", "4"])

    def test_an_unreadable_file_is_dropped_and_the_run_goes_on(self):
        path = self.put("locked", mail("<l@x.org>"))
        os.chmod(path, 0)
        self.put("ok", mail("<ok@x.org>"))
        try:
            counts = ip.poll(self.store, self.maildir, NOW)
        finally:
            os.chmod(os.path.join(self.maildir, "dropped", "locked"), 0o600) if os.path.exists(os.path.join(self.maildir, "dropped", "locked")) else None
        if os.geteuid() == 0:
            self.skipTest("root can read a file with no permissions")
        self.assertEqual(counts, {"dropped": 1, "held": 1})


class Command(PollCase):
    def test_the_command_prints_the_counts_and_refuses_a_directory_that_is_not_a_maildir(self):
        self.put("1", mail("<a@x.org>"))
        mfile = os.path.join(self.tmp.name, "MAINTAINERS")
        with open(mfile, "w") as fh:
            fh.write("ALL\nM:\tMaya <maya@example.org>\nF:\t*\n")
        done = subprocess.run([sys.executable, "-I", ip.__file__, os.path.join(self.tmp.name, "store2"), self.maildir, "--maintainers", mfile], capture_output=True, text=True)
        self.assertEqual((done.returncode, json.loads(done.stdout)), (0, {"held": 1}))
        bad = subprocess.run([sys.executable, "-I", ip.__file__, os.path.join(self.tmp.name, "s3"), self.tmp.name, "--maintainers", mfile], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)


if __name__ == "__main__":
    unittest.main()
