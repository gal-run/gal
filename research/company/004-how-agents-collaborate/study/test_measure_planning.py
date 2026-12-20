#!/usr/bin/env python3
"""Tests for measure_planning.py on a repository built here at run time, with known tag dates, weekdays, release-candidate counts
and reporters.

  python3 -I study/test_measure_planning.py          (from research/company/004-how-agents-collaborate)
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import measure_planning as mp  # noqa: E402

ENV = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.org", GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.org",
           GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")


class Repo:
    def __init__(self, path):
        self.path, self.n = path, 0
        self.git("init", "-q", "-b", "main")

    def git(self, *args, date=None):
        env = dict(ENV)
        if date:
            env["GIT_COMMITTER_DATE"] = env["GIT_AUTHOR_DATE"] = date
        return subprocess.run(["git", "-C", self.path, *args], env=env, capture_output=True, text=True, check=True).stdout

    def commit(self, message="c", files=None):
        self.n += 1
        for rel, text in (files or {}).items():
            p = os.path.join(self.path, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
            self.git("add", rel)
        with open(os.path.join(self.path, "f"), "a", encoding="utf-8") as f:
            f.write(f"{self.n}\n")
        self.git("add", "f")
        self.git("commit", "-q", "-m", message, date="2026-01-02T00:00:00+00:00")

    def tag(self, name, date):
        self.git("tag", "-a", "-m", name, name, date=date)


def build(path):
    r = Repo(path)
    r.commit("base")
    r.tag("v1.0", "2026-01-01T12:00:00+00:00")
    # cycle 1 (70 days): three rcs, two on a Sunday in the tagger's zone (one is Monday in UTC), one Monday
    r.commit("a")
    r.tag("v1.1-rc1", "2026-01-18T15:00:00-08:00")
    r.tag("v1.1-rc2", "2026-01-25T23:30:00-08:00")
    r.tag("v1.1-rc3", "2026-02-02T10:00:00-08:00")
    r.commit("b")
    r.tag("v1.1", "2026-03-12T12:00:00+00:00")
    # cycle 2 (49 days): seven rcs, all Sundays
    for i, d in enumerate(["03-15", "03-22", "03-29", "04-05", "04-12", "04-19", "04-26"], 1):
        r.commit(f"c{i}")
        r.tag(f"v1.2-rc{i}", f"2026-{d}T12:00:00+00:00")
    r.commit("Reported-by: Bob <bob@x.org>", None)
    r.commit("fix\n\nReported-by: Bob <bob@x.org>\n")
    r.commit("fix2\n\nReported-by: syzbot <syzbot@x.org>\n")
    r.tag("v1.2", "2026-04-30T12:00:00+00:00")
    # cycle 3 (91 days): two rcs on Sundays
    r.commit("d")
    r.tag("v1.3-rc1", "2026-06-07T12:00:00+00:00")
    r.tag("v1.3-rc2", "2026-06-14T12:00:00+00:00")
    r.commit("e")
    r.tag("v1.3", "2026-07-30T12:00:00+00:00")
    # cycle 4 (63 days): eight rcs on Sundays; reporters; the files the tree facts read
    for i, d in enumerate(["08-02", "08-09", "08-16", "08-23", "08-30", "09-06", "09-13", "09-20"], 1):
        r.commit(f"g{i}", files={"Documentation/roadmap-notes.rst": "x"} if i == 1 else None)
        r.tag(f"v1.4-rc{i}", f"2026-{d}T12:00:00+00:00")
    r.commit("h\n\nReported-by: syzbot+abc@syzkaller.appspotmail.com\n")
    r.commit("i\n\nReported-by: kernel test robot <lkp@intel.com>\n")
    r.commit("j\n\nReported-by: Alice <alice@x.org>\n")
    r.commit("k", files={"Documentation/ABI/obsolete/a": "What: /x\nDescription: will be removed in v9\n",
                          "Documentation/ABI/obsolete/b": "What: /y\nDescription: an old interface\n",
                          "MAINTAINERS": "A\nS:\tMaintained\n\nB\nS:\tMaintained\n\nC\nS:\tOrphan\n\nD\nS:\tSupported\n"})
    r.tag("v1.4", "2026-10-01T12:00:00+00:00")
    return r


class Planning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        build(cls.tmp.name)
        cls.gd = os.path.join(cls.tmp.name, ".git")
        cls.dates = mp.tag_dates(cls.gd)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_release_intervals_by_hand(self):
        cal = mp.calendar(self.dates, 4)
        self.assertEqual([c["days"] for c in cal["cycles"]], [70.0, 49.0, 91.0, 63.0])
        self.assertEqual((cal["H10_cycles_in_56_84_days"], cal["H10_of"]), (2, 4))

    def test_a_sunday_is_judged_in_the_tags_own_zone(self):
        cal = mp.calendar(self.dates, 4)
        self.assertEqual([c["rc_on_sunday"] for c in cal["cycles"]], [2, 7, 2, 8])     # rc2 of v1.1 is Monday in UTC, Sunday at -08:00
        self.assertEqual(cal["H11_rc_tags"], 20)
        self.assertAlmostEqual(cal["H11"], 19 / 20)

    def test_the_number_of_release_candidates(self):
        cal = mp.calendar(self.dates, 4)
        self.assertEqual([c["rcs"] for c in cal["cycles"]], [3, 7, 2, 8])
        self.assertAlmostEqual(cal["H12"], 0.5)

    def test_automated_reporters_by_hand(self):
        t = mp.trailers(self.gd, self.dates, 2)           # the last two cycles: v1.2..v1.3 and v1.3..v1.4
        self.assertEqual(t["cycles"], [("v1.2", "v1.3"), ("v1.3", "v1.4")])
        self.assertEqual(t["non_merge_commits"], 2 + 12)  # d, e; then g1..g8, h, i, j, k
        self.assertEqual(t["with_automated_reporter"], 2)  # h (syzbot+...) and i (kernel test robot); the cycle before has syzbot too, outside
        self.assertAlmostEqual(t["H13"], 2 / 14)
        self.assertEqual(dict(t["D4_top_reporters"]), {"syzbot+abc@syzkaller.appspotmail.com": 1, "kernel test robot": 1})
        self.assertEqual(dict(t["D4_families_exploratory"]), {"syzbot": 1, "kernel test robot (0-day)": 1})

    def test_three_cycles_reach_the_syzbot_of_cycle_two(self):
        t = mp.trailers(self.gd, self.dates, 3)
        self.assertEqual(t["with_automated_reporter"], 3)
        self.assertEqual(dict(t["D4_families_exploratory"]), {"syzbot": 2, "kernel test robot (0-day)": 1})

    def test_tree_facts_at_the_latest_tag(self):
        f = mp.tree_facts(self.gd, "v1.4")
        self.assertEqual((f["D1_roadmap_paths"], f["D1_first_five"]), (1, ["Documentation/roadmap-notes.rst"]))
        self.assertEqual((f["D2_obsolete_abi_files"], f["D2_planning_a_removal"]), (2, 1))
        self.assertEqual(f["D3_maintainers_status"], {"Maintained": 2, "Orphan": 1, "Supported": 1})

    def test_command_line_writes_the_data_file_and_the_verdicts(self):
        out = os.path.join(self.tmp.name, "out.json")
        done = subprocess.run([sys.executable, "-I", os.path.join(HERE, "measure_planning.py"), self.gd, out, "--release-cycles", "4",
                               "--trailer-cycles", "2"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(out, encoding="utf-8") as f:
            data = json.load(f)
        # 2 of 4 cycles in range is below the registered 18 of 20 (scaled), 95% Sundays is above 90%, 50% is below 80%, 14.3% is above 5%
        self.assertEqual(data["supported"], {"H10": False, "H11": True, "H12": False, "H13": True})


if __name__ == "__main__":
    unittest.main()
