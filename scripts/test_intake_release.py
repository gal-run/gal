"""Tests of scripts/intake_release.py, with the real `ssh-keygen` and real keys. Run: python3 -I scripts/test_intake_release.py

What must hold: a message is released only by a record that names exactly it, this store and a registered maintainer, signed by that maintainer's key in the
allowed-signers file, inside its time window, once. Everything else is refused, the message stays held, and nothing is half-done."""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from email.message import EmailMessage
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_release as ir  # noqa: E402
import intake_store as st  # noqa: E402

NOW = 1_800_000_000
DIFF = "---\n a | 1 +\n\ndiff --git a/a b/a\n--- a/a\n+++ b/a\n@@ -1 +1,2 @@\n x\n+y\n"
HAVE_KEYGEN = shutil.which("ssh-keygen") is not None


def keygen(directory, name, passphrase=""):
    path = os.path.join(directory, name)
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", passphrase, "-C", name, "-f", path], check=True, capture_output=True)
    return path


def sign(key, record_path, namespace=ir.NAMESPACE):
    subprocess.run(["ssh-keygen", "-q", "-Y", "sign", "-f", key, "-n", namespace, record_path], check=True, capture_output=True)
    with open(record_path + ".sig", "rb") as fh:
        return fh.read()


def mail(mid, subject="[PATCH] fix", body=None, reply=None):
    m = EmailMessage()
    m["Message-ID"], m["From"], m["Subject"], m["Date"] = mid, "Ann <ann@example.org>", subject, "Sun, 20 Dec 2026 12:00:00 +0000"
    if reply:
        m["In-Reply-To"] = reply
    m.set_content(body if body is not None else f"Fix a typo.\n\n{DIFF}")
    return m.as_bytes()


@unittest.skipUnless(HAVE_KEYGEN, "ssh-keygen is not installed")
class Release(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.t = self.tmp.name
        self.root = os.path.join(self.t, "store")
        self.store = st.Store(self.root, {"Maya": "maya@example.org", "Zed": "zed@example.org"})
        self.maya = keygen(self.t, "maya")
        self.zed = keygen(self.t, "zed")
        self.stranger = keygen(self.t, "stranger")
        self.allowed = os.path.join(self.t, "allowed_signers")
        self.write_allowed({"Maya": self.maya, "Zed": self.zed})
        self.assertEqual(self.store.receive(mail("<a@x>"), NOW).status, "held")

    def tearDown(self):
        self.tmp.cleanup()

    def write_allowed(self, keys, namespace=ir.NAMESPACE):
        with open(self.allowed, "w") as fh:
            for name, key in keys.items():
                with open(key + ".pub") as pub_fh:
                    pub = pub_fh.read().strip()
                fh.write(f'{name} namespaces="{namespace}" {pub}\n')

    def record(self, msgid="<a@x>", by="Maya", now=NOW, hours=24):
        return ir.make_record(self.store, self.root, msgid, by, now, hours)

    def signed(self, record, key=None, namespace=ir.NAMESPACE):
        path = os.path.join(self.t, "rec-%d" % len(os.listdir(self.t)))
        with open(path, "wb") as fh:
            fh.write(record)
        return record, sign(key or self.maya, path, namespace)

    def go(self, record, sig, now=NOW + 60):
        return ir.release_signed(self.store, self.root, record, sig, self.allowed, now)

    def assert_still_held(self, msgid="<a@x>"):
        self.assertEqual(self.store.state(msgid), "held")
        self.assertEqual(self.store.list_messages(), [])

    # the record
    def test_the_record_is_seven_ascii_lines_that_name_this_message_and_store(self):
        r = self.record()
        self.assertTrue(r.isascii() and r.endswith(b"\n") and b"\r" not in r)
        lines = r.decode().splitlines()
        self.assertEqual(len(lines), 7)
        f = ir.parse_record(r)
        self.assertEqual((f["msgid"], f["by"], f["store"]), ("<a@x>", "Maya", ir.store_id(self.root)))
        held = st._git(self.store.held, "show", f"{self.store._row('<a@x>')['held_commit']}:m")
        self.assertEqual(f["held-sha256"], hashlib.sha256(held).hexdigest())
        self.assertEqual(ir.epoch(f["expires"]) - ir.epoch(f["issued"]), 24 * 3600)

    def test_a_record_is_made_only_for_a_held_message_and_a_registered_name(self):
        for kwargs in ({"msgid": "<nobody@x>"}, {"by": "Nobody"}, {"by": "../x"}, {"hours": 0}, {"hours": 49}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ir.Refused):
                self.record(**kwargs)
        self.store.release("<a@x>", "Maya", NOW)
        with self.assertRaises(ir.Refused):
            self.record()

    def test_the_parser_accepts_nothing_but_the_format(self):
        good = self.record().decode()
        lines = good.splitlines()
        bad = {
            "an extra line": good + "extra: 1\n", "a missing line": "\n".join(lines[:-1]) + "\n", "swapped lines": "\n".join([lines[0], lines[2], lines[1]] + lines[3:]) + "\n",
            "CRLF": good.replace("\n", "\r\n"), "no final newline": good[:-1], "non-ASCII": good.replace("Maya", "Mayaé"), "a NUL": good.replace("by: Maya", "by: Ma\x00ya"),
            "trailing space": good.replace("by: Maya\n", "by: Maya \n"), "double space": good.replace("by: Maya", "by:  Maya"),
            "uppercase hex": re.sub(r"held-sha256: ([0-9a-f]+)", lambda m: "held-sha256: " + m.group(1).upper(), good), "short digest": re.sub(r"(held-sha256: )[0-9a-f]{64}", r"\g<1>abc", good),
            "bad time": good.replace("issued: 2027", "issued: 20x7").replace("T", "t", 1), "wrong version": good.replace("v1", "v2"), "huge": good + "x" * 4096,
        }
        for name, text in bad.items():
            with self.subTest(name=name), self.assertRaises(ir.Refused):
                ir.parse_record(text.encode("utf-8", "surrogatepass"))

    # the release
    def test_a_signed_record_releases_exactly_that_message(self):
        record, sig = self.signed(self.record())
        out = self.go(record, sig)
        self.assertEqual((out.status, out.detail), ("released", ""))
        self.assertEqual(self.store.state("<a@x>"), "released")
        self.assertEqual(len(self.store.list_messages()), 1)
        row = self.store.db.execute("SELECT * FROM release_records").fetchone()
        self.assertEqual((row["msgid"], row["by"], row["record_sha256"]), ("<a@x>", "Maya", hashlib.sha256(record).hexdigest()))
        fp = subprocess.run(["ssh-keygen", "-lf", self.maya + ".pub"], capture_output=True, text=True).stdout.split()[1]
        self.assertEqual(row["key_fingerprint"], fp)
        self.assertEqual(self.store._row("<a@x>")["decided_by"], "Maya")

    def test_a_record_cannot_be_used_twice(self):
        record, sig = self.signed(self.record())
        self.assertEqual(self.go(record, sig).status, "released")
        again = self.go(record, sig, NOW + 120)
        self.assertEqual(again.status, "refused")
        self.assertEqual(len(self.store.list_messages()), 1)
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM release_records").fetchone()[0], 1)

    def test_a_changed_record_is_refused_whatever_was_changed(self):
        record, sig = self.signed(self.record())
        text = record.decode()
        for name, changed in {"msgid": text.replace("<a@x>", "<b@x>"), "digest": re.sub(r"(held-sha256: )[0-9a-f]", r"\g<1>0" if "held-sha256: 0" not in text else r"\g<1>1", text, count=1),
                              "name": text.replace("by: Maya", "by: Zed"), "expiry": text.replace("expires: 2027", "expires: 2028")}.items():
            with self.subTest(name=name):
                self.assertEqual(self.go(changed.encode(), sig).status, "refused")
                self.assert_still_held()

    def test_the_wrong_namespace_is_refused(self):
        record, sig = self.signed(self.record(), namespace="git")
        self.assertEqual(self.go(record, sig).status, "refused")
        self.assert_still_held()

    def test_a_key_that_is_not_in_the_allowed_signers_is_refused(self):
        record, sig = self.signed(self.record(), key=self.stranger)
        self.assertEqual(self.go(record, sig).status, "refused")
        self.assert_still_held()

    def test_one_maintainers_key_cannot_sign_for_another(self):
        record, sig = self.signed(self.record(by="Zed"), key=self.maya)   # Maya's key, Zed's name
        self.assertEqual(self.go(record, sig).status, "refused")
        self.assert_still_held()

    def test_a_name_that_is_not_a_registered_maintainer_is_refused_even_with_a_valid_key(self):
        self.write_allowed({"Maya": self.maya, "Nia": self.stranger})
        record = ir.make_record(self.store, self.root, "<a@x>", "Maya", NOW, 24).decode().replace("by: Maya", "by: Nia").encode()
        record, sig = self.signed(record, key=self.stranger)
        self.assertEqual(self.go(record, sig).detail, "the record's name is not a registered maintainer")
        self.assert_still_held()

    def test_an_allowed_signers_line_for_another_namespace_does_not_count(self):
        self.write_allowed({"Maya": self.maya}, namespace="git")
        record, sig = self.signed(self.record())
        self.assertEqual(self.go(record, sig).status, "refused")
        self.assert_still_held()

    def test_the_time_window(self):
        record, sig = self.signed(self.record(now=NOW, hours=1))
        self.assertEqual(self.go(record, sig, NOW + 3601).status, "refused")        # expired
        self.assertEqual(self.go(record, sig, NOW - 301).status, "refused")         # issued in the future
        long_record = self.record(now=NOW, hours=48).decode().replace(st.iso(NOW + 48 * 3600), st.iso(NOW + 49 * 3600)).encode()
        long_record, long_sig = self.signed(long_record)
        self.assertEqual(self.go(long_record, long_sig, NOW + 60).status, "refused")  # longer than 48 hours
        self.assert_still_held()
        self.assertEqual(self.go(record, sig, NOW + 3600).status, "released")        # the last second of the window

    def test_a_record_for_another_store_is_refused(self):
        other = os.path.join(self.t, "other")
        other_store = st.Store(other, {"Maya": "maya@example.org"})
        other_store.receive(mail("<a@x>"), NOW)
        record, sig = self.signed(ir.make_record(other_store, other, "<a@x>", "Maya", NOW, 24))
        self.assertEqual(self.go(record, sig).detail, "the record is for another store")
        self.assert_still_held()

    def test_a_record_for_other_bytes_is_refused(self):
        text = self.record().decode()
        record, sig = self.signed(re.sub(r"(held-sha256: )[0-9a-f]{64}", r"\g<1>" + "e" * 64, text).encode())
        self.assertEqual(self.go(record, sig).detail, "the held message is not the one the record was made for")
        self.assert_still_held()

    def test_a_message_that_is_not_held_is_refused(self):
        record, sig = self.signed(self.record())
        self.store.discard("<a@x>", "Maya", NOW)
        self.assertEqual(self.go(record, sig).detail, "that message is not held")

    def test_a_reply_whose_parent_is_not_on_the_list_is_not_released_and_leaves_no_row(self):
        self.store.receive(mail("<r@x>", "Re: [PATCH] fix", body="Looks fine.\n", reply="<a@x>"), NOW)
        record, sig = self.signed(self.record(msgid="<r@x>"))
        out = self.go(record, sig)
        self.assertEqual((out.status, out.detail), ("refused", "parent-not-archived"))
        self.assertEqual(self.store.state("<r@x>"), "held")
        self.store.db.executescript(ir.SCHEMA)
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM release_records").fetchone()[0], 0)

    def test_garbage_is_refused_without_a_crash_and_the_message_stays_held(self):
        record, sig = self.signed(self.record())
        for name, s in {"empty": b"", "text": b"not a signature", "binary": b"\xff\xfe\x00", "truncated": sig[:60], "huge": sig + b"A" * 10000,
                        "no armor": sig.replace(b"-----BEGIN SSH SIGNATURE-----", b"----BEGIN")}.items():
            with self.subTest(name=name):
                self.assertEqual(self.go(record, s).status, "refused")
        for r in (b"", b"\xff\xfe", b"x" * 5000):
            self.assertEqual(self.go(r, sig).status, "refused")
        self.assert_still_held()

    def test_a_missing_allowed_signers_file_or_ssh_keygen_is_refused(self):
        record, sig = self.signed(self.record())
        self.assertEqual(ir.release_signed(self.store, self.root, record, sig, os.path.join(self.t, "nope"), NOW + 60).status, "refused")
        bin_dir = os.path.join(self.t, "bin-without-ssh-keygen")   # git is there, ssh-keygen is not
        os.makedirs(bin_dir)
        os.symlink(shutil.which("git"), os.path.join(bin_dir, "git"))
        with mock.patch.dict(os.environ, {"PATH": bin_dir}):
            out = self.go(record, sig)
        self.assertEqual(out.status, "refused")
        self.assertTrue(out.detail.startswith("ssh-keygen could not run"), out.detail)
        self.assert_still_held()

    # reading before deciding
    def test_show_gives_the_maintainer_a_safe_view_with_the_digest(self):
        self.store.receive(mail("<h@x>", "[PATCH] hidden", body="Reads fine \u202e but hides\n\n" + DIFF + "\x1b[2J\n"), NOW)
        out = ir.show(self.store, "<h@x>")
        self.assertIn("[U+202E]", out)
        self.assertNotIn("\u202e", out)
        self.assertFalse(any(ord(c) < 32 and c not in "\n\t" for c in out), "a control character reached the view")
        held = st._git(self.store.held, "show", f"{self.store._row('<h@x>')['held_commit']}:m")
        self.assertIn(hashlib.sha256(held).hexdigest(), out)
        with self.assertRaises(ir.Refused):
            ir.show(self.store, "<nobody@x>")

    def test_a_held_message_can_be_named_by_the_digest_of_its_id(self):
        self.assertEqual(ir.resolve_msgid(self.store, "<a@x>"), "<a@x>")
        self.assertEqual(ir.resolve_msgid(self.store, "sha256:" + hashlib.sha256(b"<a@x>").hexdigest()), "<a@x>")
        for bad in ("sha256:" + "0" * 64, "sha256:abc", "sha256:" + "A" * 64, "sha256:"):
            with self.subTest(bad=bad), self.assertRaises(ir.Refused):
                ir.resolve_msgid(self.store, bad)
        self.assertIn("state: held | kind: patch", ir.show(self.store, ir.resolve_msgid(self.store, "sha256:" + hashlib.sha256(b"<a@x>").hexdigest())))

    # the command line, end to end
    def test_the_command_line_round_trip(self):
        maint = os.path.join(self.t, "MAINTAINERS")
        with open(maint, "w") as fh:
            fh.write("Maintainers List\n----------------\n\nTHE REPOSITORY\nM:\tMaya <maya@example.org>\nL:\tpatches@example.org\nS:\tMaintained\nF:\t*\n")
        env = {"PATH": os.environ["PATH"], "HOME": self.t}

        def cli(*args, **kw):
            return subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "intake_release.py"), self.root, *args, "--maintainers", maint],
                                  capture_output=True, env=env, **kw)
        shown = cli("show", "<a@x>")
        self.assertEqual(shown.returncode, 0, shown.stderr)
        rec = cli("record", "<a@x>", "--by", "Maya")
        self.assertEqual(rec.returncode, 0, rec.stderr)
        rec_path = os.path.join(self.t, "cli-record")
        with open(rec_path, "wb") as fh:
            fh.write(rec.stdout)
        sig_path = os.path.join(self.t, "cli-record.sig")
        sign(self.maya, rec_path)
        done = cli("release-signed", rec_path, sig_path, "--allowed-signers", self.allowed)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, b"released"), done.stderr)
        again = cli("release-signed", rec_path, sig_path, "--allowed-signers", self.allowed)
        self.assertEqual(again.returncode, 1)
        self.assertEqual(cli("record", "<a@x>", "--by", "Maya").returncode, 1)   # not held any more


if __name__ == "__main__":
    unittest.main()
