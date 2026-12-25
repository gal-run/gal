"""Tests of scripts/take_series.py. Run: python3 -I scripts/test_take_series.py

Each test plays the whole way with real git and the real intake: an author works on an older commit, sends with `git format-patch`, a maintainer releases the
mails, main has moved on, and the series is taken. A refusal must leave the maintainer's repository exactly as it was.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import intake_pages as pages  # noqa: E402
import intake_series as se  # noqa: E402
import intake_store as st  # noqa: E402
import take_series as ts  # noqa: E402
from test_intake_series import NOW, git, raw, read, write  # noqa: E402

ZOE = "Zoë Örn <zoe@example.org>"
SIGNED = f"\n\nSigned-off-by: {ZOE}\n"
BLOCK = "begin\n  x = 1\n  y = 2\n  z = 3\nend\n"
TEXT = "".join(f"line {i}\n" for i in range(1, 31))


class Way(unittest.TestCase):
    """main at `base` holds a.txt and blocks.txt; the author's clone is there; then main gets ten lines at the top of both and a new file."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.t = tmp.name
        alone = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})     # not the settings of whoever runs the tests
        alone.start()
        self.addCleanup(alone.stop)
        self.upstream, self.author, self.repo = (os.path.join(self.t, d) for d in ("upstream", "author", "repo"))
        os.makedirs(self.upstream)
        git(self.upstream, "init", "-q", "-b", "main")
        self.base = self.commit(self.upstream, "The start", **{"a.txt": TEXT, "blocks.txt": BLOCK * 6})
        git(self.t, "clone", "-q", self.upstream, self.author)
        self.intro = "".join(f"intro {i}\n" for i in range(1, 11))
        self.onto = self.commit(self.upstream, "Main moves on", **{"a.txt": self.intro + TEXT, "blocks.txt": self.intro + BLOCK * 6, "c.txt": "new\n"})
        git(self.t, "clone", "-q", self.upstream, self.repo)
        git(self.repo, "config", "user.name", "Maya Mai")
        git(self.repo, "config", "user.email", "maya@example.org")
        self.root = os.path.join(self.t, "list")
        self.store = st.Store(self.root, {"Maya": "maya@example.org"})
        self.clock, self.batch = NOW, 0

    def commit(self, repo, message, **files):
        for name, text in files.items():
            write(os.path.join(repo, name), text)
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", message)
        return git(repo, "rev-parse", "HEAD").decode().strip()

    def mails(self, *options, since=None):
        out = tempfile.mkdtemp(dir=self.t)
        git(self.author, "format-patch", "-q", "--thread=shallow", "-o", out, *options, f"{since or self.base}..HEAD")
        self.batch += 1                  # git builds a message id from the commit and the second: two batches in one second would share it
        return [read(os.path.join(out, f)).replace(b".git.", b".git%d." % self.batch) for f in sorted(os.listdir(out))]

    def send(self, *mails):
        """The mails through the intake, released; their message ids."""
        ids = []
        for m in mails:
            self.clock += 10
            ids.append(se.Msg(m).msgid)
            self.assertEqual(self.store.receive(m, self.clock).status, "held")
            self.assertEqual(self.store.release(ids[-1], "Maya", self.clock + 5).status, "released")
        return ids

    def answer(self, to, text, sender="Ravi Rao <ravi@example.org>"):
        self.clock += 10
        return self.send(raw(f"answer{self.clock}@example.org", "Re: [PATCH] x", text, reply=to.strip("<>"), sender=sender))[0]

    def two_patches(self):
        self.commit(self.author, "Say three better\n\nFrom time to time a line helps.\n# not a comment  \n" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        self.commit(self.author, "Change the fifth block" + SIGNED, **{"blocks.txt": BLOCK * 4 + BLOCK.replace("y = 2", "y = 5") + BLOCK})

    def look(self):
        """Everything of the maintainer's repository that taking a series could disturb."""
        return [git(self.repo, *a) for a in (["for-each-ref"], ["status", "--porcelain=v2", "--branch"], ["worktree", "list"], ["config", "--list", "--local"])]

    def take(self, msgid, **options):
        before = self.look()
        info = ts.take(self.root, msgid, self.repo, **options)
        refs = git(self.repo, "for-each-ref").decode().splitlines()
        self.assertEqual([r for r in refs if r not in before[0].decode().splitlines()], [f"{info['head']} commit\trefs/heads/{info['branch']}"], "one new branch")
        self.assertEqual(self.look()[1:], before[1:], "nothing else in the repository changed")
        return info

    def refused(self, msgid, text, **options):
        before = self.look()
        with self.assertRaises(SystemExit) as caught:
            ts.take(self.root, msgid, self.repo, **options)
        self.assertIn(text, str(caught.exception))
        self.assertEqual(self.look(), before, "a refusal leaves the repository as it was")

    def show(self, commit, form):
        return git(self.repo, "log", "-1", f"--format={form}", commit).decode()

    def trailers(self, commit):
        return [line.split(":")[0] for line in self.show(commit, "%(trailers:only)").strip().split("\n")]

    def test_a_series_written_on_an_older_commit_joins_the_newest(self):
        self.two_patches()
        cover, one, two = self.send(*self.mails("--cover-letter", f"--base={self.base}"))
        info = self.take(two)
        self.assertEqual((info["base"], info["onto"], info["commits"]), (self.base, self.onto, 2))
        self.assertEqual(sorted(info["paths"]), ["a.txt", "blocks.txt"])
        self.assertEqual(git(self.repo, "rev-list", "--reverse", f"origin/main..{info['branch']}").decode().split()[-1], info["head"])
        self.assertEqual(git(self.repo, "show", f"{info['head']}:a.txt").decode(), self.intro + TEXT.replace("line 3\n", "line three\n"))
        self.assertEqual(git(self.repo, "show", f"{info['head']}:blocks.txt").decode(), self.intro + BLOCK * 4 + BLOCK.replace("y = 2", "y = 5") + BLOCK,
                         "the change is in the fifth block, not in the one that now stands at its old line")
        self.assertEqual(git(self.repo, "show", f"{info['head']}:c.txt").decode(), "new\n")
        for commit, sent, mid in ((f"{info['head']}~1", "HEAD~1", one), (info["head"], "HEAD", two)):
            self.assertEqual(self.show(commit, "%an <%ae> %aI"), git(self.author, "log", "-1", "--format=%an <%ae> %aI", sent).decode())
            self.assertEqual(self.show(commit, "%cn <%ce>").strip(), "Maya Mai <maya@example.org>")
            link = f"Link: https://patches.gal.run/t/{pages.slug(cover)}.html#m-{pages.slug(mid)}\n"
            self.assertEqual(self.show(commit, "%B").rstrip("\n") + "\n", git(self.author, "log", "-1", "--format=%B", sent).decode().rstrip("\n") + "\n" + link)

    def test_a_series_that_names_no_base_is_applied_where_its_files_are(self):
        self.two_patches()
        self.commit(self.author, "Say three best" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line 3!\n")})   # starts from a file the first patch made
        ids = self.send(*self.mails())
        info = self.take(ids[0])
        self.assertEqual((info["base"], info["commits"]), (self.base, 3))
        self.assertIn(self.intro + BLOCK * 4 + BLOCK.replace("y = 2", "y = 5"), git(self.repo, "show", f"{info['head']}:blocks.txt").decode())

    def test_a_series_of_new_files_alone_starts_at_main(self):
        self.commit(self.author, "Add a page" + SIGNED, **{"page.txt": "a page\n"})
        info = self.take(self.send(*self.mails())[0])
        self.assertEqual((info["base"], info["paths"]), (self.onto, ["page.txt"]))

    def test_the_new_version_is_taken_and_the_old_one_refused(self):
        self.commit(self.author, "Say three better" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        first, = self.send(*self.mails())
        self.answer(first, "Reviewed-by: Ravi Rao <ravi@example.org>\n")
        git(self.author, "commit", "-q", "--amend", "-m", "Say three best" + SIGNED)
        second, = self.send(*self.mails("-v2", f"--in-reply-to={first}"))
        self.refused(first, "version 2 is in the archive")
        info = self.take(second)
        self.assertEqual((info["not_added"], info["branch"]), ([], f"series/{pages.slug(first)}-v2"), "a review of version 1 is not one of version 2")
        self.assertEqual(self.show(info["head"], "%s").strip(), "Say three best")

    def test_the_lines_people_wrote_are_listed_and_those_a_maintainer_names_are_added(self):
        self.two_patches()
        cover, one, two = self.send(*self.mails("--cover-letter"))
        ravi = self.answer(cover, "Good.\n\nAcked-by: Ravi Rao <ravi@example.org>\n")
        ann = self.answer(one, "Works here.\n\nTested-by: Ann Lee <ANN@example.org>\nTested-by: Ann Lee <ANN@example.org>\n", sender="Ann Lee <ann@example.org>")
        sam = self.answer(ravi, "> Acked-by: Ravi Rao <ravi@example.org>\nReviewed-by: Sam Song <sam@example.org>\n", sender="Sam Song <sam@example.org>")
        eve = self.answer(two, "Reviewed-by: Ravi Rao <ravi@example.org>\n", sender="Eve <eve@example.org>")                      # speaks for someone else
        self.answer(two, "Signed-off-by: Eve <eve@example.org>\nApproved-by: Eve <eve@example.org>\n", sender="Eve <eve@example.org>")  # not a trailer a reader gives
        self.answer(two, "Shall I write this?\n> Tested-by: Eve <eve@example.org>\n", sender="Eve <eve@example.org>")                 # only quoted
        self.answer(two, "Reviewed-by: Zoë Örn <zoe@example.org>\n", sender=ZOE)                                                  # the author's own work
        self.answer(two, "Reviewed-by: E\u202eve <eve@example.org>\n", sender="Eve <eve@example.org>")                               # a character that turns the text around
        for message in (eve, one, "<nobody@example.org>"):
            self.refused(cover, "no answer to this version with a line to add", credit=(ravi, message))
        said = [{"message": ravi, "line": "Acked-by: Ravi Rao <ravi@example.org>", "patches": [1, 2]}, *[{"message": ann, "line": "Tested-by: Ann Lee <ANN@example.org>", "patches": [1]}] * 2,
                {"message": sam, "line": "Reviewed-by: Sam Song <sam@example.org>", "patches": [1, 2]}]
        info = self.take(cover)
        self.assertEqual((info["not_added"], info["said_in_the_patch"]), (said, []))
        self.assertEqual(self.trailers(info["head"]), ["Signed-off-by", "Link"], "a mail does not prove who sent it")
        git(self.repo, "branch", "-D", info["branch"])
        info = self.take(cover, credit=(ann, ravi))
        self.assertEqual(info["not_added"], said[3:])
        self.assertEqual(sorted(self.trailers(info["head"] + "~1")), ["Acked-by", "Link", "Signed-off-by", "Tested-by"])
        self.assertEqual(self.trailers(info["head"]), ["Signed-off-by", "Link", "Acked-by"], "the test was of the first patch")
        for line, commit in ((said[1]["line"], info["head"] + "~1"), (said[0]["line"], info["head"])):
            self.assertEqual(self.show(commit, "%B").split("\n").count(line), 1)

    def test_naming_one_message_does_not_let_in_another_with_the_same_line(self):
        self.two_patches()
        cover, one, two = self.send(*self.mails("--cover-letter"))
        real = self.answer(one, "Reviewed-by: Ravi Rao <ravi@example.org>\n")
        self.answer(cover, "Reviewed-by: Ravi Rao <ravi@example.org>\n")                                                           # not from Ravi
        info = self.take(cover, credit=(real,))
        self.assertEqual((self.trailers(info["head"] + "~1"), self.trailers(info["head"])), (["Signed-off-by", "Link", "Reviewed-by"], ["Signed-off-by", "Link"]))

    def test_a_review_of_someone_elses_patch_in_the_thread_does_not_count(self):
        self.commit(self.author, "Say three better" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        first, = self.send(*self.mails())
        second, = self.send(*self.mails("-v2", f"--in-reply-to={first}"))
        other = raw("other@example.org", "[PATCH] or like this", "Mine.\n\nTested-by: Sam Song <sam@example.org>\n---\ndiff --git a/a.txt b/a.txt\n--- a/a.txt\n+++ b/a.txt\n@@ -1 +1 @@\n-line 1\n+line I\n",
                    reply=second.strip("<>"), sender="Sam Song <sam@example.org>")
        self.store.receive(other, self.clock + 1), self.store.release("<other@example.org>", "Maya", self.clock + 2)
        self.answer("<other@example.org>", "Reviewed-by: Ravi Rao <ravi@example.org>\n")
        self.assertEqual(self.take(second)["not_added"], [])

    def test_whoever_made_a_patch_does_not_review_it(self):
        self.commit(self.author, "Say three better\n\nCo-developed-by: Poe, Pat <pat@example.org>\nSigned-off-by: Poe, Pat <pat@example.org>\n",      # the author forgot to sign
                    **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        mail, = self.mails("--from=Zoe At Work <zoe@work.example>")
        self.assertIn(f"\n\nFrom: {ZOE}\n".encode(), mail, "the mail names its author under the headers")
        mid, = self.send(mail)
        for name, address in (("Zoe", "zoe@example.org"), ("Zoe", "zoe@work.example"), ("Pat", "Pat@example.org"), ("Ravi", "ravi@example.org")):
            self.answer(mid, f"Reviewed-by: {name} <{address}>\n", sender=f"{name} <{address}>")
        info = self.take(mid)
        self.assertEqual([f["line"] for f in info["not_added"]], ["Reviewed-by: Ravi <ravi@example.org>"])
        self.assertEqual(self.show(info["head"], "%an <%ae>").strip(), ZOE)
        self.assertEqual([s["line"] for s in info["said_in_the_patch"]],
                         [f"From: {ZOE}", "Co-developed-by: Poe, Pat <pat@example.org>", "Signed-off-by: Poe, Pat <pat@example.org>"], "the sender is another address")

    def test_an_author_with_another_name_than_the_sender_is_shown(self):
        self.commit(self.author, "Say three better" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        mid, = self.send(*self.mails("--from=Eve <zoe@example.org>"))
        self.assertEqual([s["line"] for s in self.take(mid)["said_in_the_patch"]], [f"From: {ZOE}", f"Signed-off-by: {ZOE}"])

    def test_a_line_the_author_carried_over_is_not_doubled(self):
        ravi = "Reviewed-by: Ravi Rao <ravi@example.org>"
        self.commit(self.author, f"Say three better\n\n{ravi}" + SIGNED[1:], **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        mid, = self.send(*self.mails())
        info = self.take(mid, credit=(self.answer(mid, ravi + "\n"),))
        self.assertEqual(self.show(info["head"], "%B").count(ravi), 1)
        self.assertEqual(info["said_in_the_patch"], [{"line": ravi, "patch": 1}], "whoever takes it is told that the author wrote the line")

    def test_every_way_to_name_someone_in_the_own_message_is_shown(self):
        claims = ["reviewed-BY : Ravi Rao <ravi@example.org>", "Approved by: the maintainers", "Tested-by:\n Sam Song <sam@example.org>",
                  f"Signed-off-by: {ZOE}\n Ravi Rao <ravi@example.org>", "Signed-off-by: Ravi Rao <ravi@example.org>"]
        self.commit(self.author, "Say three better\n\n" + "\n".join(claims) + SIGNED[1:], **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        info = self.take(self.send(*self.mails())[0])
        self.assertIn("Ravi Rao", self.show(info["head"], "%(trailers:key=Reviewed-by,valueonly)"), "git takes this spelling for a review")
        self.assertEqual(info["said_in_the_patch"], [{"line": line.replace("\n", ""), "patch": 1} for line in claims])

    def test_what_does_not_fit_any_more_is_refused(self):
        self.two_patches()
        mid = self.send(*self.mails())[0]
        git(self.repo, "checkout", "-q", "-b", "other", "origin/main")
        self.commit(self.repo, "Another change of the fifth block", **{"blocks.txt": self.intro + BLOCK * 4 + BLOCK.replace("y = 2", "y = 7") + BLOCK})
        self.refused(mid, "patch 2 does not fit main at", onto="other")
        self.refused(mid, "(blocks.txt)", onto="other")

    def test_what_is_in_already_is_refused(self):
        self.commit(self.author, "Say three better" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        mid, = self.send(*self.mails())
        info = self.take(mid)
        self.refused(mid, "has a branch series/")
        git(self.repo, "branch", "-m", info["branch"], "in-already")
        self.refused(mid, "is it in already?", onto="in-already")

    def test_a_series_on_something_main_does_not_have_is_refused(self):
        unsent = self.commit(self.author, "A change that is not sent" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line III\n")})
        self.commit(self.author, "Say three better" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        self.refused(self.send(*self.mails(since=unsent))[0], "no commit in the history of main holds the files")
        self.refused(self.send(*self.mails(f"--base={unsent}", since=unsent))[0], f"based on {unsent[:12]}, which is not in the history")

    def test_a_mail_that_changed_on_the_way_is_refused(self):
        self.commit(self.author, "Say three better" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        for base in ([], [f"--base={self.base}"]):
            mail, = self.mails(*base)
            self.assertEqual(mail.count(b"\n+line three\n"), 1)
            self.refused(self.send(mail.replace(b"\n+line three\n", b"\n+line  three\n"))[0], "something changed on the way")

    def test_a_patch_without_file_ids_is_refused(self):
        self.commit(self.author, "Say three better" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        mail, = self.mails()
        lines = mail.split(b"\n")
        self.refused(self.send(b"\n".join(x for x in lines if not x.startswith(b"index ")))[0], "names no file ids")
        mail, = self.mails()
        self.refused(self.send(b"\n".join(x for x in mail.split(b"\n") if not x.startswith((b"index ", b"diff --git "))))[0], "names no file ids")

    def test_a_moved_file_and_a_new_mode_need_no_ids(self):
        git(self.author, "mv", "a.txt", "b.txt")
        os.chmod(os.path.join(self.author, "blocks.txt"), 0o755)
        self.commit(self.author, "Move a page, and make the blocks a program" + SIGNED)
        mail, = self.mails()
        self.assertNotIn(b"\nindex ", mail)
        info = self.take(self.send(mail)[0])
        self.assertEqual(git(self.repo, "show", f"{info['head']}:b.txt").decode(), self.intro + TEXT, "the move carries the newest text with it")
        self.assertTrue(git(self.repo, "ls-tree", info["head"], "blocks.txt").startswith(b"100755 "))

    def test_an_incomplete_series_is_refused(self):
        self.two_patches()
        mails = self.mails()
        self.refused(self.send(mails[0])[0], "incomplete")

    def test_without_a_name_for_the_committer_nothing_is_taken(self):
        self.commit(self.author, "Say three better" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        mid, = self.send(*self.mails())
        git(self.repo, "config", "--unset", "user.email")
        with mock.patch.dict(os.environ, {"EMAIL": "somebody@this-machine.example"}):
            self.refused(mid, "set user.name and user.email")

    def test_hooks_do_not_run(self):
        mark = os.path.join(self.t, "hook-ran")
        for name in ("applypatch-msg", "pre-applypatch", "post-applypatch", "post-checkout", "pre-commit", "commit-msg", "prepare-commit-msg", "post-commit", "reference-transaction"):
            write(os.path.join(self.repo, ".git", "hooks", name), f"#!/bin/sh\ntouch {mark}\n")
            os.chmod(os.path.join(self.repo, ".git", "hooks", name), 0o755)
        self.commit(self.author, "Say three better" + SIGNED, **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        ts.take(self.root, self.send(*self.mails())[0], self.repo)
        self.assertFalse(os.path.exists(mark), "a hook of the repository ran")

    def test_the_command_line(self):
        turned = "Tested-by: \u202eoaR ivaR\u202c <ravi@example.org>"                     # a screen that obeys the hidden characters shows Ravi Rao
        self.commit(self.author, f"Say three better\n\n{turned}" + SIGNED[1:], **{"a.txt": TEXT.replace("line 3\n", "line three\n")})
        mid, = self.send(*self.mails())
        ravi = self.answer(mid, "Reviewed-by: Ravi Rao <ravi@example.org>\n")
        run = subprocess.run([sys.executable, "-I", ts.__file__, self.root, mid, self.repo, "--onto", self.onto, "--credit", ravi], capture_output=True, text=True,
                             env={"PATH": os.environ["PATH"], "HOME": self.t}, timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr)
        info = json.loads(run.stdout)
        self.assertTrue(run.stdout.isascii())
        self.assertEqual(info["said_in_the_patch"], [{"line": turned, "patch": 1}])
        self.assertEqual(info["head"], git(self.repo, "rev-parse", info["branch"]).decode().strip())
        self.assertEqual(self.trailers(info["head"]), ["Tested-by", "Signed-off-by", "Link", "Reviewed-by"])


if __name__ == "__main__":
    unittest.main()
