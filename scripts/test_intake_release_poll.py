"""Tests of scripts/intake_release_poll.py and scripts/send_release.py, with real keys and real composed mail. Run: python3 -I scripts/test_intake_release_poll.py

A command is a mail whose Subject starts with `GAL RELEASE` or `GAL ANSWER`. It is handled once, before the normal poller, and never reaches the normal intake; any other mail is
left alone. Only a valid signature releases or publishes anything."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from email.message import EmailMessage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_poll as ip  # noqa: E402
import intake_release as ir  # noqa: E402
import intake_release_poll as rp  # noqa: E402
import intake_store as st  # noqa: E402
import send_release as sr  # noqa: E402
from test_intake_release import HAVE_KEYGEN, NOW, keygen, mail, sign  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


@unittest.skipUnless(HAVE_KEYGEN, "ssh-keygen is not installed")
class ReleasePoll(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.t = self.tmp.name
        self.root = os.path.join(self.t, "store")
        self.store = st.Store(self.root, {"Maya": "maya@example.org"})
        self.maya = keygen(self.t, "maya")
        self.allowed = os.path.join(self.t, "allowed_signers")
        with open(self.allowed, "w") as fh, open(self.maya + ".pub") as pub:
            fh.write(f'Maya namespaces="{ir.NAMESPACE}" {pub.read().strip()}\n')
        self.maildir = os.path.join(self.t, "Maildir")
        for sub in ("tmp", "new", "cur"):
            os.makedirs(os.path.join(self.maildir, sub))
        self.assertEqual(self.store.receive(mail("<a@x>"), NOW).status, "held")
        self.n = 0

    def tearDown(self):
        self.tmp.cleanup()

    def command_mail(self, msgid="<a@x>", key=None, edit=None, now=NOW):
        record = ir.make_record(self.store, self.root, msgid, "Maya", now, 24)
        path = os.path.join(self.t, "rec%d" % self.n)
        with open(path, "wb") as fh:
            fh.write(record)
        sig = sign(key or self.maya, path)
        if edit:
            record = edit(record)
        return sr.compose(record, sig, "maya@example.org", "patches@lists.gal.run")

    def put(self, data, name=None):
        self.n += 1
        name = name or "1700000000.%d.host" % self.n
        with open(os.path.join(self.maildir, "new", name), "wb") as fh:
            fh.write(data if isinstance(data, bytes) else data.as_bytes())
        return name

    def poll(self, **kw):
        return rp.poll(self.store, self.root, self.maildir, self.allowed, NOW + 60, **kw)

    def log(self):
        path = os.path.join(self.maildir, "release-log.jsonl")
        if not os.path.exists(path):
            return ""
        with open(path) as fh:
            return fh.read()

    def listing(self, *parts):
        d = os.path.join(self.maildir, *parts)
        return sorted(os.listdir(d)) if os.path.isdir(d) else []

    def test_a_signed_command_by_mail_releases_the_message_and_never_reaches_the_normal_intake(self):
        msg = self.command_mail()
        self.assertIn(b"\r\n", msg.as_bytes(), "composed with SMTP line endings, as mail is carried")
        name = self.put(msg)
        self.assertEqual(self.poll(), {"released": 1})
        self.assertEqual(self.store.state("<a@x>"), "released")
        self.assertEqual(self.listing("new"), [])
        self.assertEqual(self.listing("release", "done"), [name])
        entry = json.loads(self.log().splitlines()[0])
        self.assertEqual((entry["status"], len(entry["record"])), ("released", 16))
        self.assertNotIn("a@x", self.log())
        self.assertNotIn(name, self.log())
        self.assertEqual(ip.poll(self.store, self.maildir, NOW + 120), {})   # the normal poller finds nothing to hold

    def test_a_command_with_a_bad_signature_is_refused_and_moved_and_the_message_stays_held(self):
        stranger = keygen(self.t, "stranger")
        name = self.put(self.command_mail(key=stranger))
        self.assertEqual(self.poll(), {"refused": 1})
        self.assertEqual(self.store.state("<a@x>"), "held")
        self.assertEqual(self.listing("release", "refused"), [name])
        self.assertEqual(self.listing("new"), [])

    def test_a_tampered_record_is_refused(self):
        self.put(self.command_mail(edit=lambda r: r.replace(b"by: Maya", b"by: Maya".replace(b"Maya", b"Mayb"))))
        self.assertEqual(self.poll(), {"refused": 1})
        self.assertEqual(self.store.state("<a@x>"), "held")

    def test_other_mail_is_not_touched(self):
        for subject in ("[PATCH] fix", "Re: GAL RELEASE <a@x>", "Fwd: GAL RELEASE", "Hello GAL RELEASE", "gal release <a@x>"):
            self.put(mail("<m%d@x>" % self.n, subject))
        before = self.listing("new")
        self.assertEqual(self.poll(), {})
        self.assertEqual(self.listing("new"), before)
        self.assertEqual(self.log(), "")

    def test_a_mail_with_the_subject_but_no_signature_is_refused_and_not_left_for_the_normal_intake(self):
        name = self.put(mail("<c@x>", "GAL RELEASE <a@x>", body="Please release it.\n"))
        self.assertEqual(self.poll(), {"refused": 1})
        self.assertEqual(self.listing("release", "refused"), [name])
        self.assertEqual(ip.poll(self.store, self.maildir, NOW + 120), {})

    def test_a_multipart_command_is_refused(self):
        msg = self.command_mail()
        multi = EmailMessage()
        multi["Subject"], multi["From"], multi["To"] = msg["Subject"], "maya@example.org", "patches@lists.gal.run"
        multi.set_content(msg.get_content())
        multi.add_attachment(b"x" * 100, maintype="application", subtype="octet-stream")
        self.put(multi)
        self.assertEqual(self.poll(), {"refused": 1})
        self.assertEqual(self.store.state("<a@x>"), "held")

    def test_a_large_command_is_refused_for_its_size_and_only_the_limit_is_read(self):
        msg = self.command_mail()
        msg["X-Padding"] = "p" * (rp.MAX_BYTES + 100)
        self.put(msg)
        self.assertEqual(self.poll(), {"refused": 1})
        self.assertIn("larger than", self.log())
        self.assertEqual(self.store.state("<a@x>"), "held")

    def test_a_link_is_never_followed(self):
        real = os.path.join(self.t, "real.eml")
        with open(real, "wb") as fh:
            fh.write(self.command_mail().as_bytes())
        os.symlink(real, os.path.join(self.maildir, "new", "link"))
        self.assertEqual(self.poll(), {})
        self.assertTrue(os.path.islink(os.path.join(self.maildir, "new", "link")))
        self.assertEqual(self.store.state("<a@x>"), "held")

    TEXT = "Zoë, one change:   \n\n" + "a long line " * 120 + "\nFrom here on it is fine.\n.\n..\n\tMaya\n"

    def answer_mail(self, text=TEXT, key=None, edit=None, state="changes"):
        record = ir.make_answer(ir.store_id(self.root), "<a@x>", "Maya", state, text, NOW, 24)
        path = os.path.join(self.t, "ans%d" % self.n)
        with open(path, "wb") as fh:
            fh.write(record)
        sig = sign(key or self.maya, path)
        return sr.compose(edit(record) if edit else record, sig, "maya@example.org", "patches@lists.gal.run")

    def test_a_signed_answer_by_mail_is_published_word_for_word_and_the_log_holds_none_of_it(self):
        self.store.release("<a@x>", "Maya", NOW)
        mail_text = self.answer_mail().as_bytes()
        self.assertTrue(mail_text.isascii() and max(map(len, mail_text.splitlines())) < 200)   # nothing a mail server would change
        self.put(mail_text)
        self.assertEqual(self.poll(), {"replied": 1})
        head, _, body = self.store.list_messages()[-1].decode().partition("\n\n")
        self.assertEqual(body, self.TEXT)
        self.assertIn("X-State: changes", head)
        self.assertEqual(os.listdir(os.path.join(self.maildir, "release", "done")).__len__(), 1)
        self.assertEqual(os.listdir(os.path.join(self.maildir, "new")), [])
        self.assertNotIn("change", self.log())
        self.assertEqual(self.store.held_ids(), [])

    def test_an_answer_that_was_changed_or_signed_by_a_stranger_is_refused_and_reaches_nobody(self):
        self.store.release("<a@x>", "Maya", NOW)
        self.put(self.answer_mail(edit=lambda r: r.replace(b"state: changes", b"state: declined")))
        self.put(self.answer_mail(key=keygen(self.t, "stranger")))
        self.assertEqual(self.poll(), {"refused": 2})
        self.assertEqual((len(self.store.list_messages()), self.store.held_ids()), (1, []))

    def test_an_answer_of_the_greatest_length_still_fits_the_mail(self):
        self.store.release("<a@x>", "Maya", NOW)
        self.put(self.answer_mail("é" * ((ir.MAX_ANSWER - 1) // 2) + "\n"))
        self.assertEqual(self.poll(), {"replied": 1})

    def test_the_same_command_twice_releases_once(self):
        msg = self.command_mail()
        self.put(msg)
        self.put(msg)
        self.assertEqual(self.poll(), {"released": 1, "refused": 1})
        self.assertEqual(len(self.store.list_messages()), 1)

    def test_the_limit_leaves_the_rest_for_the_next_run(self):
        for _ in range(3):
            self.put(mail("<m%d@x>" % self.n, "GAL RELEASE x", body="nothing\n"))
        self.assertEqual(self.poll(limit=2), {"refused": 2})
        self.assertEqual(len(self.listing("new")), 1)
        self.assertEqual(self.poll(limit=2), {"refused": 1})

    def test_garbage_with_the_subject_is_refused_without_a_crash(self):
        self.put(b"Subject: GAL RELEASE x\n\n\xff\xfe\x00 not a record")
        self.put(b"Subject: GAL RELEASE y\n\n")
        self.assertEqual(self.poll(), {"refused": 2})

    def test_the_command_line(self):
        self.put(self.command_mail(now=int(time.time())))   # the command line uses the real clock
        maint = os.path.join(self.t, "MAINTAINERS")
        with open(maint, "w") as fh:
            fh.write("Maintainers List\n----------------\n\nTHE REPOSITORY\nM:\tMaya <maya@example.org>\nS:\tMaintained\nF:\t*\n")
        run = subprocess.run([sys.executable, "-I", os.path.join(HERE, "intake_release_poll.py"), self.root, self.maildir, "--allowed-signers", self.allowed, "--maintainers", maint],
                             capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": self.t})
        self.assertEqual((run.returncode, json.loads(run.stdout)), (0, {"released": 1}), run.stderr)
        missing = subprocess.run([sys.executable, "-I", os.path.join(HERE, "intake_release_poll.py"), self.root, os.path.join(self.t, "nope"), "--allowed-signers", self.allowed],
                                 capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": self.t})
        self.assertEqual(missing.returncode, 2)


class SendRelease(unittest.TestCase):
    RECORD = b"gal-list-release v1\nstore: " + b"a" * 32 + b"\nmsgid: <m@x>\nheld-sha256: " + b"b" * 64 + b"\nby: Maya\nissued: 2027-01-15T08:00:00Z\nexpires: 2027-01-16T08:00:00Z\n"
    SIG = b"-----BEGIN SSH SIGNATURE-----\nU1NIU0lH\n-----END SSH SIGNATURE-----\n"

    def test_the_mail_is_one_plain_ascii_part_with_the_record_then_the_signature(self):
        msg = sr.compose(self.RECORD, self.SIG, "maya@example.org", "patches@lists.gal.run")
        self.assertEqual(msg["Subject"], "GAL RELEASE <m@x>")
        self.assertFalse(msg.is_multipart())
        self.assertEqual(msg.get_content_type(), "text/plain")
        self.assertEqual(msg["Content-Transfer-Encoding"], "7bit")
        self.assertTrue(msg.as_bytes().isascii())
        body = msg.get_content()
        self.assertTrue(body.startswith(self.RECORD.decode()))
        self.assertTrue(body.rstrip("\n").endswith("-----END SSH SIGNATURE-----"))
        self.assertEqual(rp.split_command(msg.as_bytes()), (self.RECORD, self.SIG))

    def test_it_refuses_what_ssh_keygen_did_not_make(self):
        for record, sig in ((self.RECORD, b"not a signature"), (self.RECORD, self.SIG.replace(b"U1NI", b"\xc3\xa9")), (self.RECORD.replace(b"Maya", b"Ma\xc3\xa9"), self.SIG)):
            with self.subTest(sig=sig[:12]), self.assertRaises(SystemExit):
                sr.compose(record, sig, "maya@example.org", "patches@lists.gal.run")

    def test_the_command_line_prints_without_sending(self):
        with tempfile.TemporaryDirectory() as t:
            for name, data in (("rec", self.RECORD), ("sig", self.SIG)):
                with open(os.path.join(t, name), "wb") as fh:
                    fh.write(data)
            run = subprocess.run([sys.executable, "-I", os.path.join(HERE, "send_release.py"), os.path.join(t, "rec"), os.path.join(t, "sig"), "--from", "maya@example.org"],
                                 capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("Subject: GAL RELEASE <m@x>", run.stdout)
        self.assertIn("To: patches@lists.gal.run", run.stdout)


if __name__ == "__main__":
    unittest.main()
