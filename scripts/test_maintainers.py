#!/usr/bin/env python3
"""Tests for get_maintainer.py and for the MAINTAINERS file of this repository.

  python3 -I scripts/test_maintainers.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import get_maintainer as gm  # noqa: E402

SAMPLE = """Header text that is not a section.

ALPHA AREA
M:	A Person <a@example.org>
R:	B Reviewer <b@example.org>
L:	list@example.org
S:	Maintained
F:	alpha/
F:	top*.md
X:	alpha/vendored/

BETA AREA
L:	list@example.org
S:	Orphan
F:	beta/file.txt

THE REST
L:	list@example.org
S:	Maintained
F:	*
"""


class GetMaintainer(unittest.TestCase):
    def setUp(self):
        self.sections = gm.parse(SAMPLE)

    def titles(self, path):
        return [s["title"] for s in gm.areas_for(self.sections, path)]

    def test_sections_need_a_file_pattern_and_a_title_in_capitals(self):
        self.assertEqual([s["title"] for s in self.sections], ["ALPHA AREA", "BETA AREA", "THE REST"])

    def test_a_directory_pattern_covers_everything_below_it(self):
        self.assertEqual(self.titles("alpha/deep/file.py"), ["ALPHA AREA"])

    def test_an_excluded_path_leaves_the_section(self):
        self.assertEqual(self.titles("alpha/vendored/x.py"), [])

    def test_a_star_stays_within_one_directory(self):
        self.assertEqual(self.titles("top-notes.md"), ["ALPHA AREA"])
        self.assertEqual(self.titles("sub/top-notes.md"), [])

    def test_a_path_belongs_to_every_matching_section(self):
        self.assertEqual(self.titles("beta/file.txt"), ["BETA AREA"])

    def test_the_rest_matches_only_the_top_level_and_only_when_nothing_else_does(self):
        self.assertEqual(self.titles("README.md"), ["THE REST"])
        self.assertEqual(self.titles("deep/dir/file"), [])
        self.assertEqual(self.titles("top-notes.md"), ["ALPHA AREA"])      # THE REST also matches it, and is left out

    def test_a_diff_names_its_paths(self):
        diff = "diff --git a/alpha/x.py b/alpha/x.py\n--- a/alpha/x.py\n+++ b/alpha/x.py\n@@\n+1\n"
        self.assertEqual(gm.paths_of_diff(diff), ["alpha/x.py"])


class TheRealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(HERE, "..", "MAINTAINERS"), encoding="utf-8") as f:
            cls.sections = gm.parse(f.read())

    def titles(self, path):
        return [s["title"] for s in gm.areas_for(self.sections, path)]

    def test_every_section_has_a_list_a_status_and_a_profile_or_is_the_catch_all(self):
        for s in self.sections:
            self.assertIn("L", s, s["title"])
            self.assertIn(s["S"][0], ("Supported", "Maintained", "Odd Fixes", "Orphan", "Obsolete"), s["title"])

    def test_known_paths_land_in_the_right_area(self):
        self.assertEqual(self.titles("research/agent-configuration/002-what-are-the-parts/README.md"), ["AGENT CONFIGURATION RESEARCH"])
        self.assertEqual(self.titles("research/company/004-how-agents-collaborate/prereg.md"), ["COMPANY RESEARCH"])
        self.assertEqual(self.titles("AGENTS.md"), ["AGENT INSTRUCTIONS"])
        self.assertEqual(self.titles("scripts/check_hidden_text.py"), ["REPOSITORY CHECKS"])
        self.assertEqual(self.titles("infra/terraform/main.tf"), ["INFRASTRUCTURE AS CODE"])
        self.assertEqual(self.titles("README.md"), ["THE REPOSITORY"])

    def test_the_command_line_names_the_areas(self):
        done = subprocess.run([sys.executable, "-I", os.path.join(HERE, "get_maintainer.py"), "SECURITY.md"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("SECURITY", done.stdout)


if __name__ == "__main__":
    unittest.main()
