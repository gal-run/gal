"""Tests of scripts/intake_pages.py. Run: python3 -I scripts/test_intake_pages.py

Text that outsiders wrote must stay text on the page: escaped, never a link, no invisible character, and nothing on the page that loads or runs. Where a thread stands is
what a maintainer said, whatever a sender writes. The feed is well-formed and leads to the pages."""
import os
import re
import stat
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_message as im  # noqa: E402
import intake_pages as ip  # noqa: E402
import intake_store as st  # noqa: E402

ALLOWED_TAGS = {"html", "head", "meta", "title", "style", "body", "header", "h1", "h2", "nav", "p", "ul", "li", "a", "pre", "article", "footer", "span"}
ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def message(msgid, subject="[PATCH] fix", frm="Ann <ann@example.org>", body="Fix a typo.\n", parent=None, pictures=0):
    d = im.Decision(True, [], msgid, "ann@example.org", frm, subject, parent or "", parent or "", "Sun, 20 Dec 2026 12:00:00 +0000", body, "patch", [], pictures)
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


def pages(out, kind=".html"):
    found = {}
    for base, _, files in os.walk(out):
        for f in files:
            if not f.endswith(kind):
                continue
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

    def test_a_message_says_how_many_pictures_were_left_out(self):
        p = pages(build([message("<a@x.org>", pictures=1), message("<b@x.org>", "[IDEA] b", pictures=3), message("<c@x.org>", "[IDEA] c")]))
        said = [re.findall(r"\d pictures? left out", v) for k, v in p.items() if k.startswith("t/")]
        self.assertCountEqual(said, [["1 picture left out"], ["3 pictures left out"], []])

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
        self.assertEqual(sorted(os.listdir(out)), ["feed.atom", "index.html", "t"])


class Standing(unittest.TestCase):
    """Through the real store, so that what is on the page is what a sender's mail and a maintainer's answer really become."""
    COMMIT = "1234567890abcdef1234567890abcdef12345678"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = st.Store(os.path.join(self.tmp.name, "store"), {"Maya": "maya@example.org"})
        self.now = 1_800_000_000

    def send(self, msgid, subject="[PATCH] fix", headers="", body="", parent="", frm="Ann"):
        self.now += 1
        raw = (f"Message-ID: {msgid}\nFrom: {frm} <ann@example.org>\nSubject: {subject}\n" + (f"In-Reply-To: {parent}\n" if parent else "") + headers
               + f"\n{body}diff --git a/a b/a\n--- a/a\n+++ b/a\n@@ -1 +1 @@\n-a\n+b\n").encode()
        self.assertEqual(self.store.receive(raw, self.now).status, "held")
        self.assertEqual(self.store.release(msgid, "Maya", self.now).status, "released")

    def answer(self, state, parent="<a@x.org>", text="Thank you.\n"):
        self.now += 1
        self.assertEqual(self.store.reply(parent, f"<m{self.now}@gal.run>", text, "Maya", self.now, state).status, "replied")

    def seen(self):
        """(the words after the subject on the index, the line that opens the thread's page)"""
        out = os.path.join(self.tmp.name, "out-%d-%d" % (self.now, len(os.listdir(self.tmp.name))))
        ip.render(ip.read_list(self.store.list), out)
        p = pages(out)
        return re.search(r'<li>.*?<span class="meta">(.*?)</span>', p["index.html"], re.S)[1], re.search(r"</nav>\n<p>(.*?)</p>", next(v for k, v in p.items() if k != "index.html"))[1]

    def test_a_patch_waits_until_a_maintainer_answers(self):
        self.send("<a@x.org>")
        self.assertEqual(self.seen(), ("1 message · waiting for a maintainer", "Waiting for a maintainer to answer."))

    def test_each_answer_says_where_the_patch_stands(self):
        for state, word, line in (("answered", "answered", "A maintainer has answered"), ("changes", "changes asked", "asked for a change"), ("declined", "declined", "Declined"),
                                  ("withdrawn", "withdrawn", "Withdrawn"), ("accepted " + self.COMMIT, "accepted as 1234567890ab", "It is in main as commit 1234567890ab.")):
            with self.subTest(state=state):
                self.setUp()
                self.send("<a@x.org>")
                self.answer(state)
                index, top = self.seen()
                self.assertEqual(index, "2 messages · " + word)
                self.assertIn(line, top)

    def test_a_new_version_waits_again_and_the_index_names_it(self):
        self.send("<a@x.org>")
        self.answer("changes")
        self.send("<b@x.org>", "[PATCH v2] fix", parent="<a@x.org>")
        self.assertEqual(self.seen(), ("version 2 · 3 messages · waiting for a maintainer", "Version 2. Waiting for a maintainer to answer."))
        self.answer("accepted " + self.COMMIT, "<b@x.org>")
        self.assertEqual(self.seen()[0], "version 2 · 4 messages · accepted as 1234567890ab")

    def test_a_plain_answer_never_takes_back_a_decision_and_a_later_decision_replaces_it(self):
        self.send("<a@x.org>")
        self.answer("changes")
        self.answer("answered")
        self.assertIn("changes asked", self.seen()[0])
        self.answer("declined")
        self.assertIn("declined", self.seen()[0])

    def test_a_reply_that_quotes_a_newer_version_is_not_one(self):
        self.send("<a@x.org>")
        self.answer("declined")
        self.send("<b@x.org>", "Re: [PATCH v7] fix", parent="<a@x.org>")
        self.assertEqual(self.seen()[0], "3 messages · declined")

    def test_nothing_a_sender_writes_sets_the_state(self):
        forged = "accepted " + self.COMMIT
        for name, kw in {"a header": {"headers": f"X-State: {forged}\n"}, "a folded header": {"headers": f"X-Other: x\n X-State: {forged}\n"},
                         "the text": {"body": f"X-State: {forged}\n\n"}, "a line end hidden in the subject": {"subject": f"=?utf-8?q?=5BPATCH=5D_x=0D=0AX-State=3A_accepted_{self.COMMIT}?="}}.items():
            with self.subTest(name):
                self.setUp()
                self.send("<a@x.org>", **kw)
                self.assertIn("waiting for a maintainer", self.seen()[0])
        raw = f"Message-ID: <n@x.org>\nFrom: =?utf-8?q?Ann=0D=0AX-State=3A_accepted_{self.COMMIT}?= <ann@example.org>\nSubject: fix\n\ntext\n".encode()
        self.assertEqual(self.store.receive(raw, self.now + 9).status, "dropped")   # a line end hidden in the name never gets that far

    def test_a_removed_message_says_so(self):
        self.send("<a@x.org>")
        self.assertEqual(self.store.take_down("<a@x.org>", "Maya", "a private address", self.now + 1).status, "taken-down")
        self.assertEqual(self.seen(), ("2 messages · removed", "Removed by a maintainer: the reason is in the replies."))

    def test_a_state_this_program_does_not_know_is_no_state(self):
        for odd in ("accepted", "accepted 123", "merged", "answered now"):
            d = im.Decision(True, [], "<b@x.org>", "maya@example.org", "Maya <maya@example.org>", "Re: fix", "<a@x.org>", "<a@x.org>", "", "x\n", "reply")
            out = build([message("<a@x.org>"), im.normalise(d, "2026-12-20T12:00:01Z", X_State=odd)])
            self.assertIn("2 messages · waiting for a maintainer", pages(out)["index.html"], odd)


class Feed(unittest.TestCase):
    A = "{http://www.w3.org/2005/Atom}"

    def of(self, out):
        return ET.fromstring(pages(out, ".atom")["feed.atom"])

    def test_newest_first_and_every_entry_leads_to_its_message(self):
        out = build([message("<a@x.org>", "[PATCH] alpha"), message("<b@x.org>", "Re: [PATCH] alpha", parent="<a@x.org>", body="One change, please.\n"), message("<c@x.org>", "[PATCH] gamma")])
        root, html = self.of(out), pages(out)
        entries = root.findall(self.A + "entry")
        self.assertEqual([e.find(self.A + "title").text for e in entries], ["[PATCH] gamma", "Re: [PATCH] alpha", "[PATCH] alpha"])
        self.assertEqual(entries[1].find(self.A + "content").text, "One change, please.\n")
        for e in entries:
            self.assertEqual([len(e.findall(self.A + k)) for k in ("id", "title", "updated", "author", "link")], [1] * 5)
            page, anchor = e.find(self.A + "link").get("href").removeprefix("https://patches.gal.run/").split("#")
            self.assertIn(f'id="{anchor}"', html[page])
        self.assertEqual(len({e.find(self.A + "id").text for e in entries}), 3)
        self.assertEqual(root.find(self.A + "updated").text, entries[0].find(self.A + "updated").text)
        self.assertIn('<a href="feed.atom">', html["index.html"])

    def test_markup_and_characters_xml_cannot_carry_stay_text(self):
        body = f"{Hostile.PAYLOAD} ]]> &amp; {chr(0x202E)}{chr(0xFFFE)}{chr(0xFFFF)} end\n"
        entry = self.of(build([message("<h@x.org>", subject=Hostile.PAYLOAD, frm='"</name><b>" <e@example.org>', body=body)])).find(self.A + "entry")
        self.assertEqual(entry.find(self.A + "title").text, Hostile.PAYLOAD)
        self.assertEqual(entry.find(self.A + "author").find(self.A + "name").text, "</name><b>")
        self.assertEqual(entry.find(self.A + "content").text, f"{Hostile.PAYLOAD} ]]> &amp; [U+202E]{chr(0xFFFD) * 2} end\n")

    def test_it_holds_the_newest_fifty_and_leaves_out_what_nobody_can_read(self):
        out = build([message(f"<n{i}@x.org>", f"[PATCH] {i}") for i in range(ip.FEED_MAX + 3)], extra_raw=("not-m",))
        self.assertEqual([e.find(self.A + "title").text for e in self.of(out).findall(self.A + "entry")], [f"[PATCH] {i}" for i in range(ip.FEED_MAX + 2, 2, -1)])

    def test_an_empty_list_is_a_feed_without_entries(self):
        out = tempfile.mkdtemp()
        ip.render([], out)
        self.assertEqual((self.of(out).findall(self.A + "entry"), self.of(out).find(self.A + "updated").text), ([], "1970-01-01T00:00:00Z"))


class Arrivals(unittest.TestCase):
    """The page that tells a sender whether a mail arrived. Its source is the private index, so the first question is what it must not say."""

    NOON = 1_798_200_000   # 25 December 2026, 12:00 UTC

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.store = st.Store(self.root, {"Maya": "maya@example.org"})
        self.index = os.path.join(self.root, "index.sqlite")

    def send(self, name, minute, body="Hello.\n", kind="plain"):
        raw = (f"Message-ID: <{name}@secret.example>\nFrom: Zoe Private <{name}@secret.example>\nSubject: [BUG] {name} subject\n"
               f"Content-Type: text/{kind}; charset=utf-8\n\n{body}").encode()
        return self.store.receive(raw, self.NOON + 60 * minute).status

    def lines(self, now=None):
        return re.findall(r"<li>(.*?)</li>", ip.arrivals(self.index, now or self.NOON + 3600))

    def test_each_mail_has_its_minute_and_what_became_of_it_newest_first(self):
        for n, name in enumerate(["taken", "read", "gone", "waits"]):
            self.assertEqual(self.send(name, n), "held")
        self.assertEqual(self.send("html", 9, "<p>x</p>", "html"), "dropped")
        self.store.release("<taken@secret.example>", "Maya", self.NOON + 900)
        self.store.discard("<read@secret.example>", "Maya", self.NOON + 900)
        self.store.release("<gone@secret.example>", "Maya", self.NOON + 900)
        self.store.take_down("<gone@secret.example>", "Maya", "a reason", self.NOON + 960)
        self.assertEqual(self.lines(), [
            "25 December 2026, 12:09: refused, because it held something other than plain text and pictures: another file, or HTML with no plain text beside it",
            "25 December 2026, 12:03: waiting for a maintainer to read it",
            "25 December 2026, 12:02: removed from the list by a maintainer",
            "25 December 2026, 12:01: read by a maintainer, and not put in the list",
            "25 December 2026, 12:00: in the list"])

    def test_nothing_of_a_mail_but_its_minute_and_its_fate_is_on_the_page(self):
        for name in ("held", "answered"):
            self.send(name, 1, "WORDS-OF-THE-MAIL\n")
        self.send("refused", 2, "")
        self.store.release("<answered@secret.example>", "Maya", self.NOON + 100)
        self.store.reply("<answered@secret.example>", "<r@gal.run>", "ANSWER\n", "Maya", self.NOON + 200)
        page = ip.arrivals(self.index, self.NOON + 3600)
        for private in ("secret", "Zoe", "BUG", "subject:", "WORDS", "ANSWER", "Maya", "held@", ip.slug("<held@secret.example>")):
            self.assertNotIn(private, page)
        self.assertEqual(len(self.lines()), 3, "an answer of a maintainer is not a mail that arrived")
        self.assertEqual(set(re.findall(r"<([a-z0-9]+)", page)) - ALLOWED_TAGS, set())
        self.assertEqual(re.findall(r'(?:href|src)="([^"]*)"', page), ["index.html"])

    def test_every_reason_a_mail_is_refused_for_reads_as_a_sentence(self):
        source = "".join(Path(m.__file__).read_text(encoding="utf-8") for m in (im, st))
        reasons = set(re.findall(r'(?:_Drop\(|_drop\(|Decision\(False, \[)"([a-z-]+)"', source)) | {"no-message-id", "many-message-ids"}
        self.assertGreater(len(reasons), 12)
        self.assertEqual(set(ip.REFUSED) - reasons, set(), "a reason that no longer exists")
        for reason in reasons | {"<b>new-one</b>"}:
            self.assertRegex(ip.fate(reason), r"^refused, because (it|its|too many|\d+) [A-Za-z0-9 ,:]+$")
        self.assertEqual(set(ip.FATE), {"held", "released", "discarded", "taken-down"})

    def test_it_shows_the_newest_and_says_when_we_last_looked(self):
        self.store.db.executemany("INSERT INTO drops VALUES ('empty', ?)", [(self.NOON + 60 * n,) for n in range(ip.ARRIVALS_MAX + 5)])
        self.store.db.commit()
        found = self.lines()
        self.assertEqual(len(found), ip.ARRIVALS_MAX)
        self.assertTrue(found[0].startswith("25 December 2026, 12:54: "), found[0])
        self.assertIn("We last looked for new mail on 1 January 2027, 09:05.", ip.arrivals(self.index, 1_798_794_300))

    def test_no_mail_yet(self):
        self.assertIn("No mail yet.", ip.arrivals(self.index, self.NOON))

    def test_the_command_replaces_the_page_whole_and_the_web_server_can_read_it(self):
        out = Path(tempfile.mkdtemp()) / "arrivals.html"
        run = lambda index: subprocess.run([sys.executable, "-I", ip.__file__, "--arrivals", index, str(out)], capture_output=True, text=True, umask=0o077)
        self.assertEqual(run(self.index).returncode, 0)
        self.assertEqual(stat.S_IMODE(out.stat().st_mode), 0o644)
        before = out.read_bytes()
        self.send("a", 1)
        with out.open("rb") as reader:
            self.assertEqual(run(self.index).returncode, 0)
            self.assertEqual(reader.read(), before, "whoever opened the old page still gets it whole")
        before = out.read_bytes()
        nothing = os.path.join(self.root, "nothing.sqlite")
        for wrong in (nothing, self.root):
            self.assertEqual(run(wrong).returncode, 1)
            self.assertEqual(out.read_bytes(), before)
        self.assertFalse(os.path.exists(nothing), "reading makes no file")
        self.assertEqual(os.listdir(out.parent), ["arrivals.html"])

    def test_it_never_writes_the_index(self):
        self.send("a", 1)
        before = Path(self.index).read_bytes()
        os.chmod(self.index, 0o400)
        ip.arrivals(self.index, self.NOON)
        self.assertEqual(Path(self.index).read_bytes(), before)

    def test_the_index_of_threads_leads_to_it(self):
        self.assertIn('<a href="arrivals.html">Did my mail arrive?</a>', pages(build([]))["index.html"])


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
        self.assertEqual(pages(a, ""), pages(b, ""))

    def test_the_command_line(self):
        repo = make_list([message("<a@x.org>")])
        out = tempfile.mkdtemp()
        done = subprocess.run([sys.executable, "-I", ip.__file__, repo, out], capture_output=True, text=True)
        self.assertEqual((done.returncode, "1 thread(s)" in done.stdout), (0, True))
        self.assertEqual(subprocess.run([sys.executable, "-I", ip.__file__], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
