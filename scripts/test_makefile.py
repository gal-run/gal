"""Tests of the Makefile and the contributor container's pins. Run: python3 -I scripts/test_makefile.py

`make` runs against a small fake tree in a temporary directory (the real Makefile with stub checks), so the failing paths are exercised as
well as the passing ones. The container itself is not built here: this checks what the Makefile would run and what the Dockerfile pins."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAVE_MAKE = shutil.which("make") is not None


def make(tree, *args):
    return subprocess.run(["make", "-C", tree, *args], capture_output=True, text=True)


@unittest.skipUnless(HAVE_MAKE, "GNU make is not installed")
class MakefileCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tree = self.tmp.name
        shutil.copy(os.path.join(ROOT, "Makefile"), self.tree)
        os.makedirs(os.path.join(self.tree, "scripts"))
        self.put("scripts/check_hidden_text.py", "import sys\nsys.exit(0)\n")

    def put(self, name, text, mode=None):
        path = os.path.join(self.tree, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)
        if mode:
            os.chmod(path, mode)


class Targets(MakefileCase):
    def test_make_alone_lists_the_targets(self):
        out = make(self.tree).stdout
        for name in ("check", "hidden-text", "test-scripts", "container-check", "check-study", "patch-check"):
            self.assertRegex(out, rf"(?m)^  {name}\s")

    def test_a_clean_tree_passes_and_runs_every_script_test(self):
        self.put("scripts/test_a.py", "print('a ran')\n")
        self.put("scripts/test_b.py", "print('b ran')\n")
        done = make(self.tree, "check")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("a ran", done.stdout)
        self.assertIn("b ran", done.stdout)

    def test_a_failing_script_test_fails_the_check(self):
        self.put("scripts/test_a.py", "print('a ran')\n")
        self.put("scripts/test_b.py", "import sys\nsys.exit(1)\n")
        self.put("scripts/test_c.py", "print('c ran')\n")
        done = make(self.tree, "check")
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn("c ran", done.stdout)  # it stops at the first failure

    def test_a_failing_hidden_text_check_fails_the_check(self):
        self.put("scripts/check_hidden_text.py", "import sys\nsys.exit(1)\n")
        self.assertNotEqual(make(self.tree, "check").returncode, 0)

    def test_a_tree_with_no_script_tests_and_no_scanner_still_passes_and_says_so(self):
        done = make(self.tree, "check")
        self.assertEqual(done.returncode, 0)
        self.assertIn("no scripts/test_*.py in this tree", done.stdout)
        self.assertIn("no config-scan in this tree", done.stdout)

    def test_check_study_needs_a_name_and_runs_that_studys_check(self):
        none = make(self.tree, "check-study")
        self.assertEqual(none.returncode, 2)
        self.assertIn("say which", none.stdout)
        self.assertEqual(make(self.tree, "check-study", "STUDY=nope").returncode, 2)
        self.put("research/area/001-x/check.sh", "#!/bin/sh\necho study-ran\n", 0o755)
        done = make(self.tree, "check-study", "STUDY=001-x")
        self.assertEqual((done.returncode, "study-ran" in done.stdout), (0, True))
        self.put("research/area/003-z/check.sh", "#!/bin/sh\necho z-ran\n", 0o644)  # six of the repository's check.sh files are not executable
        done = make(self.tree, "check-study", "STUDY=003-z")
        self.assertEqual((done.returncode, "z-ran" in done.stdout), (0, True), done.stdout + done.stderr)
        self.put("research/area/002-y/check.sh", "#!/bin/sh\nexit 3\n", 0o755)
        self.put("research/area/004-w/check.sh", "#!/bin/sh\necho w-ran\n", 0o755)
        done = make(self.tree, "check-studies")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("w-ran", done.stdout)  # it goes on past a failure
        self.assertIn("FAILED: 002-y", done.stdout)

    def test_patch_check_is_skipped_when_the_checker_is_absent(self):
        self.assertEqual(make(self.tree, "patch-check").returncode, 0)


class Container(MakefileCase):
    def test_without_an_engine_it_says_what_to_do_and_exits_2(self):
        done = make(self.tree, "container-image", "ENGINE=")
        self.assertEqual(done.returncode, 2)
        self.assertIn("make check", done.stdout)

    def test_a_container_run_has_no_network_a_read_only_tree_and_no_capabilities(self):
        done = make(self.tree, "-n", "container-check", "ENGINE=docker")
        self.assertEqual(done.returncode, 0, done.stderr)
        run = [line for line in done.stdout.splitlines() if line.startswith("docker run ")][0]
        for flag in ("--network none", "--read-only", "--cap-drop ALL", "--security-opt no-new-privileges", ":/work:ro", "make check"):
            self.assertIn(flag, run)
        self.assertNotIn("--privileged", run)


class Dockerfile(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "docker", "contributor", "Dockerfile"), encoding="utf-8") as fh:
            self.text = fh.read()

    def test_the_base_image_is_pinned_by_digest(self):
        self.assertRegex(self.text, r"(?m)^FROM ubuntu:24\.04@sha256:[0-9a-f]{64}$")
        self.assertNotIn(":latest", self.text)

    def test_node_is_pinned_by_version_and_a_checksum_that_is_checked(self):
        self.assertRegex(self.text, r"(?m)^ARG NODE_VERSION=v\d+\.\d+\.\d+$")
        for arch in ("AMD64", "ARM64"):
            self.assertRegex(self.text, rf"(?m)^ARG NODE_SHA256_{arch}=[0-9a-f]{{64}}$")
        self.assertIn("sha256sum -c -", self.text)
        self.assertLess(self.text.index("sha256sum -c -"), self.text.index("tar -xJf"))  # verified before it is unpacked

    def test_it_runs_as_a_user_who_is_not_root_and_defaults_to_the_check(self):
        self.assertRegex(self.text, r"(?m)^USER contributor$")
        self.assertRegex(self.text, r'(?m)^CMD \["make", "check"\]$')

    def test_it_installs_nothing_from_a_floating_script(self):
        self.assertNotRegex(self.text, r"\|\s*(ba)?sh\b")  # no curl | sh


if __name__ == "__main__":
    unittest.main()
