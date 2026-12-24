#!/usr/bin/env python3
"""Tests for check_patch.py, on patches written here as `git format-patch` writes them.

  python3 -I scripts/test_check_patch.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_patch as cp  # noqa: E402

SHA = "a" * 40


def patch(subject="Fix the thing", body="Why: it broke.\n\nSigned-off-by: Ann <ann@example.org>\n", author="Ann <ann@example.org>",
          files=(("research/x.md", "+one line\n"),)):
    diff = "".join(f"diff --git a/{p} b/{p}\n--- a/{p}\n+++ b/{p}\n@@ -0,0 +1 @@\n{c}" for p, c in files)
    return (f"From {SHA} Mon Sep 17 00:00:00 2001\nFrom: {author}\nDate: Sat, 19 Dec 2026 10:00:00 +0000\nSubject: [PATCH] {subject}\n\n"
            f"{body}---\n research/x.md | 1 +\n\n{diff}-- \n2.43.0\n")


def codes(text, **kw):
    return {f.code for f in cp.check(text, **kw)}


class CheckPatch(unittest.TestCase):
    def test_a_good_patch_has_no_findings(self):
        self.assertEqual(cp.check(patch()), [])

    def test_no_signoff_is_an_error_for_an_outsider(self):
        self.assertIn("no-signoff", codes(patch(body="Why: it broke.\n")))

    def test_the_author_must_sign(self):
        self.assertIn("signoff-not-author", codes(patch(body="Why.\n\nSigned-off-by: Bob <bob@example.org>\n")))

    def test_an_agent_never_signs(self):
        body = "Why.\n\nSigned-off-by: Claude <noreply@anthropic.com>\nCo-Authored-By: Claude <noreply@anthropic.com>\n"
        self.assertIn("agent-signed-off", codes(patch(body=body, author="galvc-seat <galvc-seat@vc.gal.run>"), as_agent=True))
        self.assertIn("agent-signed-off", codes(patch(body=body, author="Claude <noreply@anthropic.com>")))

    def test_an_agents_patch_needs_no_signoff_and_should_name_the_agent(self):
        ok = "Why.\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n"
        self.assertEqual(codes(patch(body=ok, author="galvc-seat <galvc-seat@vc.gal.run>"), as_agent=True), set())
        self.assertIn("agent-not-named", codes(patch(body="Why.\n", author="galvc-seat <galvc-seat@vc.gal.run>"), as_agent=True))

    def test_a_long_change_needs_a_description(self):
        big = (("research/x.md", "+a\n+b\n+c\n+d\n+e\n+f\n+g\n"),)
        self.assertIn("no-description", codes(patch(body="Signed-off-by: Ann <ann@example.org>\n", files=big)))

    def test_hidden_characters_are_an_error(self):
        self.assertIn("hidden-characters", codes(patch(subject="Fix\u200b the thing")))
        self.assertIn("hidden-characters", codes(patch(body="Why \u202e.\n\nSigned-off-by: Ann <ann@example.org>\n")))

    def test_a_patch_may_not_add_agent_configuration(self):
        self.assertIn("agent-config", codes(patch(files=(("CLAUDE.md", "+do this\n"),))))
        self.assertIn("agent-config", codes(patch(files=((".mcp.json", "+{}\n"),))))
        self.assertIn("agent-config", codes(patch(files=(("research/x/.cursorrules", "+x\n"),))))

    def test_an_agents_file_below_the_root_is_agent_configuration_but_the_root_one_is_not(self):
        self.assertIn("agent-config", codes(patch(files=(("research/x/AGENTS.md", "+x\n"),))))
        self.assertIn("agent-config", codes(patch(files=(("sub/GEMINI.md", "+x\n"),))))
        self.assertNotIn("agent-config", codes(patch(files=(("AGENTS.md", "+x\n"),))))

    def test_unicode_tag_characters_and_private_use_are_hidden_characters(self):
        self.assertEqual(cp.hidden_characters("a\U000E0041b\ue000c"), ["U+E000", "U+E0041"])
        self.assertEqual(cp.hidden_characters("plain text\twith\nwhitespace and ünïcode"), [])

    def test_the_maintainer_only_files_get_a_warning(self):
        found = {f.code: f.level for f in cp.check(patch(files=(("AGENTS.md", "+x\n"),)))}
        self.assertEqual(found.get("maintainer-only"), "warn")
        self.assertNotIn("agent-config", found)

    def test_a_secret_shaped_string_is_an_error(self):
        self.assertIn("secret", codes(patch(files=(("research/x.md", "+key AKIAABCDEFGHIJKLMNOP\n"),))))

    def test_unknown_trailers_and_long_lines_warn(self):
        found = {f.code: f.level for f in cp.check(patch(body="x " * 50 + "\n\nSigned-off-by: Ann <ann@example.org>\nWidget-by: Z\n"))}
        self.assertEqual((found.get("line-width"), found.get("unknown-trailer")), ("warn", "warn"))

    def test_naming_the_issue_a_patch_closes_is_a_known_trailer(self):
        self.assertNotIn("unknown-trailer", codes(patch(body="Why.\n\nCloses: git-bug 0b42f16\nSigned-off-by: Ann <ann@example.org>\n")))

    def test_html_mail_is_refused(self):
        self.assertIn("plain-text", codes(patch(body="<html><body>Hello</body></html>\n\nSigned-off-by: Ann <ann@example.org>\n")))

    def test_a_series_is_split_at_each_from_line(self):
        two = patch(subject="One") + patch(subject="Two")
        self.assertEqual(len(cp.split_series(two)), 2)

    def test_the_command_line_exits_one_on_an_error_and_zero_when_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad, good = os.path.join(tmp, "bad.patch"), os.path.join(tmp, "good.patch")
            with open(bad, "w", encoding="utf-8") as f:
                f.write(patch(body="Why.\n"))
            with open(good, "w", encoding="utf-8") as f:
                f.write(patch())
            run = lambda f: subprocess.run([sys.executable, "-I", os.path.join(HERE, "check_patch.py"), f], capture_output=True, text=True)  # noqa: E731
            self.assertEqual(run(bad).returncode, 1)
            self.assertEqual(run(good).returncode, 0)


if __name__ == "__main__":
    unittest.main()
