"""Tests of study/measure_artifacts.py. Run: python3 -I study/test_measure_artifacts.py"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure_artifacts as ma  # noqa: E402


def found(paths, files=None):
    return ma.classify(paths, lambda p: (files or {}).get(p, ""))["artifacts"]


class Matching(unittest.TestCase):
    def test_contributing_at_the_root_under_github_docs_and_the_kernels_process_folder(self):
        for path in ("CONTRIBUTING.md", "contributing.rst", "HACKING", "HACKING.md", "CONTRIBUTE.txt", "DEVELOPING.md", ".github/CONTRIBUTING.md",
                     "docs/contributing.md", "doc/HACKING.md", "Documentation/process/howto.rst", "docs/contributing/index.md"):
            self.assertIsNotNone(found([path])["contributing"], path)
        for path in ("src/CONTRIBUTING.md", "CONTRIBUTORS", "contributors.md", "docs/guide/contributing.md", "notes/HACKING"):
            self.assertIsNone(found([path])["contributing"], path)

    def test_conduct(self):
        for path in ("CODE_OF_CONDUCT.md", "code-of-conduct.md", "CONDUCT.md", ".github/CODE_OF_CONDUCT.md", "docs/code_of_conduct.md"):
            self.assertIsNotNone(found([path])["conduct"], path)
        self.assertIsNone(found(["docs/misconduct.md", "src/CODE_OF_CONDUCT.md"])["conduct"])

    def test_owners_means_ownership_not_credits(self):
        for path in ("MAINTAINERS", "MAINTAINERS.md", "OWNERS", "CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS"):
            self.assertIsNotNone(found([path])["owners"], path)
        for path in ("AUTHORS", "CREDITS", "CONTRIBUTORS.md", "src/OWNERS"):
            self.assertIsNone(found([path])["owners"], path)

    def test_governance(self):
        for path in ("GOVERNANCE.md", "CHARTER.md", "STEERING.md", "governance/README.md", "docs/governance.md"):
            self.assertIsNotNone(found([path])["governance"], path)
        self.assertIsNone(found(["src/governance.py", ".github/GOVERNANCE.md"])["governance"])  # .github is not a place for governance in the prereg

    def test_environment_is_a_root_file_only(self):
        for path in ("Makefile", "GNUmakefile", "justfile", "Taskfile.yml", "Dockerfile", "Dockerfile.dev", ".devcontainer/devcontainer.json", "flake.nix", "shell.nix"):
            self.assertIsNotNone(found([path])["environment"], path)
        for path in ("src/Makefile", "docs/Makefile", "tools/Dockerfile", "Makefile.am"):
            self.assertIsNone(found([path])["environment"], path)

    def test_templates_need_an_issue_or_pull_request_template_in_github_or_gitlab(self):
        for path in (".github/ISSUE_TEMPLATE/bug.md", ".github/PULL_REQUEST_TEMPLATE.md", ".gitlab/issue_templates/Bug.md", ".github/pull_request_template.md"):
            self.assertIsNotNone(found([path])["templates"], path)
        for path in (".github/workflows/ci.yml", ".github/dependabot.yml", "docs/ISSUE_TEMPLATE.md"):
            self.assertIsNone(found([path])["templates"], path)

    def test_architecture(self):
        for path in ("ARCHITECTURE.md", "DESIGN.md", "docs/architecture.md", "doc/design/overview.md", "Documentation/internals/x.rst", "docs/internals.md"):
            self.assertIsNotNone(found([path])["architecture"], path)
        self.assertIsNone(found(["src/design.md", "docs/guide/architecture.md"])["architecture"])

    def test_security(self):
        for path in ("SECURITY.md", ".github/SECURITY.md", "docs/security.md"):
            self.assertIsNotNone(found([path])["security"], path)
        self.assertIsNone(found(["src/SECURITY.md"])["security"])

    def test_matching_ignores_case(self):
        self.assertIsNotNone(found(["code_of_conduct.MD", "makefile", "Contributing.MD"])["conduct"])
        self.assertIsNotNone(found(["makefile"])["environment"])

    def test_readme_and_licence_are_recorded_apart_from_the_nine(self):
        m = ma.classify(["README.rst", "COPYING", "src/a.c"], lambda p: "")
        self.assertEqual((m["readme"], m["license"], m["count"]), (True, True, 0))
        m = ma.classify(["LICENSE-APACHE", "readme.md"], lambda p: "")
        self.assertEqual((m["readme"], m["license"]), (True, True))
        m = ma.classify(["src/README.md", "docs/LICENSE"], lambda p: "")
        self.assertEqual((m["readme"], m["license"]), (False, False))  # root only


class Phrase(unittest.TestCase):
    def test_the_first_contribution_phrase_is_read_in_the_matched_guide(self):
        paths = ["CONTRIBUTING.md"]
        for text in ("Getting Started\n", "Your FIRST PATCH goes to the list", "We welcome every new contributor", "label: good first issue", "Hello newcomers"):
            self.assertEqual(found(paths, {"CONTRIBUTING.md": text})["first_contribution_phrase"], "CONTRIBUTING.md", text)
        self.assertIsNone(found(paths, {"CONTRIBUTING.md": "Run the tests before you push.\n"})["first_contribution_phrase"])

    def test_without_a_guide_there_is_no_phrase_and_the_count_counts_it_once(self):
        self.assertIsNone(found(["README.md"], {"README.md": "getting started"})["first_contribution_phrase"])
        m = ma.classify(["CONTRIBUTING.md", "MAINTAINERS"], lambda p: "first patch")
        self.assertEqual(m["count"], 3)  # contributing, owners, phrase

    def test_for_a_folder_the_first_file_is_read(self):
        paths = ["Documentation/process/howto.rst", "Documentation/process/a-first.rst", "Documentation/other.rst"]
        read = lambda p: "newcomer" if p == "Documentation/process/a-first.rst" else "nothing"  # noqa: E731
        self.assertEqual(ma.classify(paths, read)["artifacts"]["first_contribution_phrase"], "Documentation/process/a-first.rst")


class Elsewhere(unittest.TestCase):
    def test_the_kernels_conduct_and_security_pages_are_found_one_level_down(self):
        paths = ["Documentation/process/code-of-conduct.rst", "Documentation/process/security-bugs.rst", "MAINTAINERS", "README"]
        e = ma.elsewhere(paths)
        self.assertEqual((e["conduct"], e["security"], e["owners"]), ("Documentation/process/code-of-conduct.rst", "Documentation/process/security-bugs.rst", "MAINTAINERS"))
        self.assertIsNone(ma.classify(paths, lambda p: "")["artifacts"]["conduct"])  # the registered rule does not see it

    def test_three_parts_at_most(self):
        self.assertIsNotNone(ma.elsewhere(["a/b/CONTRIBUTING.md"])["contributing"])
        self.assertIsNone(ma.elsewhere(["a/b/c/CONTRIBUTING.md"])["contributing"])

    def test_vendored_and_test_folders_do_not_count(self):
        for folder in ("vendor", "third_party", "node_modules", "testdata", "test", "tests", "examples", "fixtures", "deps"):
            self.assertIsNone(ma.elsewhere([f"{folder}/lib/CODE_OF_CONDUCT.md"])["conduct"], folder)
            self.assertIsNone(ma.elsewhere([f"{folder.upper()}/CODEOWNERS"])["owners"], folder)
        self.assertIsNotNone(ma.elsewhere(["src/CODEOWNERS"])["owners"])

    def test_a_folder_named_like_the_artifact_counts_and_the_first_path_wins(self):
        e = ma.elsewhere(["docs/governance/process.md", "b/GOVERNANCE.md"])
        self.assertEqual(e["governance"], "b/GOVERNANCE.md")  # sorted, so the first
        self.assertIsNotNone(ma.elsewhere(["x/design/overview.md"])["architecture"])

    def test_environment_templates_and_the_phrase_are_not_widened(self):
        self.assertEqual(sorted(ma.elsewhere(["src/Makefile", "a/.github/ISSUE_TEMPLATE/x.md"])), ["architecture", "conduct", "contributing", "governance", "owners", "security"])


class Layout(unittest.TestCase):
    def test_counts(self):
        m = ma.classify(["README.md", "src/a.py", "src/test/t.py", "tests/b.py", "docs/x.md", "docs/tests-guide.md", "bin/test"], lambda p: "")["layout"]
        self.assertEqual((m["root_entries"], m["files"]), (5, 7))
        self.assertAlmostEqual(m["test_share"], 2 / 7)  # a folder named test or tests, not a file (bin/test) or a name that contains it
        self.assertAlmostEqual(m["docs_share"], 2 / 7)

    def test_an_empty_tree(self):
        m = ma.classify([], lambda p: "")
        self.assertEqual(m["count"], 0)
        self.assertIsNone(m["layout"]["test_share"])


class FromGit(unittest.TestCase):
    def test_a_real_repository(self):
        with tempfile.TemporaryDirectory() as d:
            run = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True, text=True,  # noqa: E731
                                            env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@x",
                                                 "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@x"}).stdout.strip()
            run("init", "-q", "-b", "main")
            for name, text in (("CONTRIBUTING.md", "Getting started\n"), ("MAINTAINERS", "X\n"), ("src/Makefile", "all:\n"), ("with space/naïve.txt", "x\n")):
                path = os.path.join(d, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
            run("add", "-A")
            run("commit", "-q", "-m", "c")
            m = ma.measure(d, run("rev-parse", "HEAD"))
            self.assertEqual(m["artifacts"]["contributing"], "CONTRIBUTING.md")
            self.assertEqual(m["artifacts"]["first_contribution_phrase"], "CONTRIBUTING.md")
            self.assertIsNone(m["artifacts"]["environment"])  # src/Makefile is not at the root
            self.assertEqual(m["layout"]["files"], 4)  # the file name with a space and a non-ASCII letter is read whole


    def test_a_guide_that_is_not_utf8_and_a_file_name_that_is_not_either_do_not_stop_the_reader(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "-C", d, "init", "-q", "-b", "main"], check=True, capture_output=True)
            guide, other = b"Getting started, caf\xe9 \xff ok\n", b"x\n"
            stream = (b"commit refs/heads/main\nauthor a <a@x> 1600000000 +0000\ncommitter a <a@x> 1600000000 +0000\ndata 1\nc\n"
                      b"M 100644 inline CONTRIBUTING.md\ndata %d\n%s\n" % (len(guide), guide)
                      + b"M 100644 inline caf\xe9.txt\ndata %d\n%s\n" % (len(other), other))
            subprocess.run(["git", "-C", d, "fast-import", "--quiet"], input=stream, check=True, capture_output=True)
            m = ma.measure(d, "main")
            self.assertEqual(m["artifacts"]["contributing"], "CONTRIBUTING.md")
            self.assertEqual(m["artifacts"]["first_contribution_phrase"], "CONTRIBUTING.md")
            self.assertEqual(m["layout"]["files"], 2)


if __name__ == "__main__":
    unittest.main()
