"""Tests of scripts/intake_pages.py. Run: python3 -I scripts/test_intake_pages.py

Text that outsiders wrote must stay text on the page: escaped, never a link, no invisible character, and nothing on the page that loads or runs."""
import os
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_message as im  # noqa: E402
import intake_pages as ip  # noqa: E402
import intake_store as st  # noqa: E402

ALLOWED_TAGS = {"html", "head", "meta", "title", "style", "body", "header", "h1", "h2", "nav", "p", "ul", "li", "a", "pre", "article", "footer", "span"}
ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def message(msgid, subject="[PATCH] fix", frm="Ann <ann@example.org>", body="Fix a typo.\n", parent=None):
    d = im.Decision(True, [], msgid, "ann@example.org", frm, subject, parent or "", parent or "", "Sun, 20 Dec 2026 12:00:00 +0000", body, "patch")
    return im.normalise(d, "2026-12-20T12:00:00Z")


def make_list(messages, extra_raw=()):
    d = tempfile.mkdtemp()
    subprocess.run(["git", "init", "--bare", "-q", "-b", "master", "--template=", d], check=True, env=ENV)
    for i, raw in enumerate(messages):
        st._commit(d, raw, f"c{i}", 1_800_000_000 + i)
    for name in extra_raw:  # a commit that holds something that is not a message
        blob = subprocess.run(["git", "-C", d, "hash-object", "-w", "--stdin"], input=b"x", capture_output=True, check=True, env=ENV).stdout.decode().strip()
        tree = subprocess.run(["git", "-C", d, "mktree"], input=f"100644 blob {blob}\t{name}\n".encode(), capture_output=True, check=True, env=ENV).stdout.decode().strip()
        head = st._head(d)
        env = {**ENV, "GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": "x@x", "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@x"}
        c = subprocess.run(["git", "-C", d, "commit-tree", tree, *(["-p", head] if head else []), "-m", "odd"], capture_output=True, check=True, env=env).stdout.decode().strip()
        subprocess.run(["git", "-C", d, "update-ref", "refs/heads/master", c], check=True, env=ENV)
    return d


def build(messages, extra_raw=()):
    repo, out = make_list(messages, extra_raw), tempfile.mkdtemp()
    ip.render(ip.read_list(repo), out)
    return out


def pages(out):
    found = {}
    for base, _, files in os.walk(out):
        for f in files:
            with open(os.path.join(base, f), encoding="utf-8") as fh:
                found[os.path.relpath(os.path.join(base, f), out)] = fh.read()
    return found


class Structure(unittest.TestCase):
    def test_threads_and_the_index(self):
        out = build([message("<a@x.org>", "[PATCH] alpha"), message("<b@x.org>", "Re: [PATCH] alpha", parent="<a@x.org>", body="One change, please.\n"),
                     message("<c@x.org>", "[PATCH] gamma")])
        p = pages(out)
        self.assertEqual(sorted(k for k in p if k.startswith("t/")).__len__(), 2)
        self.assertIn("alpha", p["index.html"])
        self.assertIn("gamma", p["index.html"])
        self.assertIn("2 messages", p["index.html"])
        thread = next(v for k, v in p.items() if k.startswith("t/") and "One change, please." in v)
        self.assertEqual(thread.count("<article"), 2)
        self.assertIn('class="reply"', thread)

    def test_an_empty_list(self):
        out = tempfile.mkdtemp()
        repo = tempfile.mkdtemp()
        subprocess.run(["git", "init", "--bare", "-q", "-b", "master", "--template=", repo], check=True, env=ENV)
        ip.render(ip.read_list(repo), out)
        self.assertIn("No messages yet.", pages(out)["index.html"])

    def test_a_reply_to_something_unknown_starts_its_own_thread_and_a_self_reply_is_not_a_reply(self):
        p = pages(build([message("<a@x.org>", parent="<missing@x.org>"), message("<b@x.org>", parent="<b@x.org>")]))
        self.assertEqual(len([k for k in p if k.startswith("t/")]), 2)
        self.assertTrue(all('class="reply"' not in v for k, v in p.items() if k.startswith("t/")))

    def test_a_take_down_note_is_a_reply_in_the_same_thread(self):
        with tempfile.TemporaryDirectory() as root:
            s = st.Store(root, {"Maya": "maya@example.org"})
            raw = (b"Message-ID: <o@x.org>\nFrom: Ann <ann@example.org>\nSubject: [PATCH] oops\n\n" + b"diff --git a/a b/a\n--- a/a\n+++ b/a\n@@ -1 +1 @@\n-a\n+b\n")
            s.receive(raw, 1_800_000_000)
            s.release("<o@x.org>", "Maya", 1_800_000_001)
            s.take_down("<o@x.org>", "Maya", "a private address", 1_800_000_002)
            out = tempfile.mkdtemp()
            ip.render(ip.read_list(s.list), out)
            threads = [v for k, v in pages(out).items() if k.startswith("t/")]
            self.assertEqual(len(threads), 1)
            self.assertIn("A maintainer removed this message: a private address", threads[0])


class Hostile(unittest.TestCase):
    PAYLOAD = '<script>alert(1)</script><img src=x onerror=alert(1)>"><b>x</b>'

    def test_nothing_an_outsider_wrote_becomes_markup(self):
        raw = message("<h@x.org>", subject=self.PAYLOAD, frm=f"{self.PAYLOAD} <e@example.org>", body=self.PAYLOAD + "\n")
        for name, text in pages(build([raw])).items():
            tags = set(re.findall(r"<\s*/?\s*([a-zA-Z][a-zA-Z0-9]*)", text))
            self.assertLessEqual({t.lower() for t in tags}, ALLOWED_TAGS, name)
            self.assertNotIn("<script", text, name)
            self.assertNotIn("onerror=alert(1)>", text.replace("onerror=alert(1)&gt;", ""), name)
        thread = next(v for k, v in pages(build([raw])).items() if k.startswith("t/"))
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", thread)

    def test_a_sender_name_that_carries_markup_is_escaped(self):
        raw = message("<s@x.org>", frm='"Eve <b>bold</b><script>x</script>" <e@example.org>')
        thread = next(v for k, v in pages(build([raw])).items() if k.startswith("t/"))
        self.assertIn("&lt;b&gt;bold&lt;/b&gt;", thread)
        self.assertNotIn("<b>bold", thread)
        self.assertNotIn("<script>x", thread)

    def test_no_text_becomes_a_link(self):
        body = "see http://evil.example/x and https://evil.example/y and <a href=\"http://evil.example\">z</a>\n"
        thread = next(v for k, v in pages(build([message("<l@x.org>", body=body)])).items() if k.startswith("t/"))
        self.assertIn("http://evil.example/x", thread)
        self.assertNotIn('href="http', thread)
        self.assertEqual(thread.count("<a "), 1)  # only the page's own link back to the index

    def test_characters_that_hide_or_move_text_are_shown_as_markers(self):
        body = f"safe{chr(0x202E)}txt.exe and {chr(0xE0041)} and {chr(0x200B)}end\n"
        out = build([message("<c@x.org>", body=body)])
        text = "".join(pages(out).values())
        for marker in ("[U+202E]", "[U+E0041]", "[U+200B]"):
            self.assertIn(marker, text)
        for raw in (chr(0x202E), chr(0xE0041), chr(0x200B)):
            self.assertNotIn(raw, text)

    def test_the_pages_load_and_run_nothing(self):
        for name, text in pages(build([message("<a@x.org>")])).items():
            self.assertIn("default-src 'none'", text, name)
            for banned in ("src=", "<script", "<link", "<iframe", "<form", "<img", "@import", "url("):
                self.assertNotIn(banned, text, f"{name}: {banned}")
            self.assertNotRegex(text, r'(?:href|action)="https?://', name)

    def test_every_page_says_that_what_is_sent_is_published_with_the_senders_address(self):
        for name, text in pages(build([message("<a@x.org>")])).items():
            self.assertIn("is published here once a maintainer has read it, with the sender", text, name)
            self.assertIn("never removed from the record", text, name)

    def test_file_names_are_hashes_never_message_identifiers(self):
        out = build([message("<../../etc/passwd@x.org>"), message("<a b;rm -rf@x.org>")])
        for base, _, files in os.walk(os.path.join(out, "t")):
            for f in files:
                self.assertRegex(f, r"^[0-9a-f]{16}\.html$")
        self.assertEqual(sorted(os.listdir(out)), ["index.html", "t"])


class Robust(unittest.TestCase):
    def test_a_commit_that_is_not_a_message_is_shown_as_unreadable_and_the_build_goes_on(self):
        out = build([message("<a@x.org>")], extra_raw=("not-m",))
        p = pages(out)
        self.assertIn("(unreadable message)", "".join(p.values()))
        self.assertIn("[PATCH] fix", p["index.html"])

    def test_the_same_list_gives_the_same_bytes(self):
        repo = make_list([message("<a@x.org>", "[PATCH] one"), message("<b@x.org>", "Re: one", parent="<a@x.org>"), message("<c@x.org>", "[PATCH] two")])
        a, b = tempfile.mkdtemp(), tempfile.mkdtemp()
        ip.render(ip.read_list(repo), a)
        ip.render(ip.read_list(repo), b)
        self.assertEqual(pages(a), pages(b))

    def test_the_command_line(self):
        repo = make_list([message("<a@x.org>")])
        out = tempfile.mkdtemp()
        done = subprocess.run([sys.executable, "-I", ip.__file__, repo, out], capture_output=True, text=True)
        self.assertEqual((done.returncode, "1 thread(s)" in done.stdout), (0, True))
        self.assertEqual(subprocess.run([sys.executable, "-I", ip.__file__], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
