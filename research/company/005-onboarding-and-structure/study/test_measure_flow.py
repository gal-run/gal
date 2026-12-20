"""Tests of study/measure_flow.py. Run: python3 -I study/test_measure_flow.py"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import measure_flow as mf  # noqa: E402

DAY, T = mf.DAY, 1000 * mf.DAY  # the pin


def at(days_before_pin):
    return T - int(days_before_pin * DAY)


class Arrival(unittest.TestCase):
    def test_share_of_the_years_authors_who_are_new(self):
        commits = [(at(900), "a"), (at(100), "a"), (at(50), "b"), (at(10), "c"), (at(500), "d")]  # d is old and silent this year
        m = mf.flow(commits, T)
        self.assertEqual((m["authors_in_window"], m["newcomers_in_window"]), (3, 2))
        self.assertAlmostEqual(m["arrival"], 2 / 3)

    def test_commits_after_the_pin_are_ignored(self):
        m = mf.flow([(at(100), "a"), (T + DAY, "b")], T)
        self.assertEqual(m["authors_in_window"], 1)

    def test_an_empty_history_has_no_ratio(self):
        m = mf.flow([], T)
        self.assertIsNone(m["arrival"])
        self.assertIsNone(m["concentration"])

    def test_the_window_edge_a_commit_exactly_365_days_before_the_pin_is_outside_the_last_year(self):
        m = mf.flow([(at(365), "a")], T)
        self.assertEqual(m["authors_in_window"], 0)

    def test_an_author_whose_first_commit_is_exactly_on_the_window_edge_is_not_a_newcomer_of_the_year(self):
        m = mf.flow([(at(365), "a"), (at(10), "a")], T)
        self.assertEqual((m["authors_in_window"], m["newcomers_in_window"]), (1, 0))


def cohort(n, returning_at_days, first_days_before_pin=400):
    """n newcomers whose first commit is `first_days_before_pin` before the pin; the first k of them commit again after the given gaps."""
    commits = []
    for i in range(n):
        first = at(first_days_before_pin)
        commits.append((first, f"n{i}"))
        if i < len(returning_at_days):
            commits.append((first + int(returning_at_days[i] * DAY), f"n{i}"))
    return commits


class Return(unittest.TestCase):
    def test_return_rate_and_the_median_gap(self):
        gaps = [10, 20, 30, 40, 50, 60, 70, 80, 90, 300]  # ten of 25 come back within a year; skewed, so the median is not the mean
        m = mf.flow(cohort(25, gaps) + [(at(400) + 400 * DAY, "n20")], T)  # a late second commit (400 days) does not count
        self.assertEqual((m["cohort"], m["returned"]), (25, 10))
        self.assertAlmostEqual(m["return_rate"], 0.4)
        self.assertEqual(m["median_days_to_second"], 55)

    def test_a_cohort_below_twenty_gives_no_rate_but_keeps_the_count(self):
        m = mf.flow(cohort(19, [5] * 10), T)
        self.assertIsNone(m["return_rate"])
        self.assertAlmostEqual(m["return_rate_any_size"], 10 / 19)

    def test_the_cohort_is_those_whose_first_commit_is_13_to_24_months_back(self):
        in_window = cohort(20, [], 400)
        too_new = cohort(20, [], 300)
        too_old = cohort(20, [], 800)
        for tag, extra in (("new", too_new), ("old", too_old)):
            renamed = [(t, f"{tag}{w}") for t, w in extra]
            self.assertEqual(mf.flow(in_window + renamed, T)["cohort"], 20, tag)

    def test_the_cohort_edges(self):
        m = mf.flow([(at(365), "edge-in"), (at(730), "edge-out"), (at(729.5), "in2")], T)
        self.assertEqual(m["cohort"], 2)  # exactly 365 days back is in; exactly 730 days back is not

    def test_a_second_commit_exactly_a_year_after_the_first_counts(self):
        m = mf.flow([(at(400), "a"), (at(400) + 365 * DAY, "a")], T)
        self.assertEqual(m["returned"], 1)
        m = mf.flow([(at(400), "a"), (at(400) + 365 * DAY + 1, "a")], T)
        self.assertEqual(m["returned"], 0)


class Concentration(unittest.TestCase):
    def test_the_top_tenth_of_authors(self):
        commits = [(at(5), "big")] * 91 + [(at(5), f"s{i}") for i in range(9)]  # ten authors, one writes 91 of 100
        self.assertAlmostEqual(mf.flow(commits, T)["concentration"], 0.91)

    def test_one_author_is_all_of_it(self):
        self.assertEqual(mf.flow([(at(5), "a")] * 4, T)["concentration"], 1.0)

    def test_the_tenth_rounds_up(self):
        commits = [(at(5), f"a{i}") for i in range(11)]  # 11 authors: the top tenth is 2 authors
        self.assertAlmostEqual(mf.flow(commits, T)["concentration"], 2 / 11)


class Bots(unittest.TestCase):
    def test_names_and_addresses(self):
        for name, email in (("dependabot[bot]", "x@y"), ("x", "49699333+dependabot[bot]@users.noreply.github.com"), ("renovate", "r@y"),
                            ("GitHub Actions", "github-actions@github.com"), ("x", "build-bot@y.org")):
            self.assertTrue(mf.is_bot(name, email), (name, email))
        for name, email in (("Ann Botha", "ann@example.org"), ("Abbott", "abbott@example.org")):
            self.assertFalse(mf.is_bot(name, email), (name, email))


class FromGit(unittest.TestCase):
    BASE = 1_600_000_000

    def commit(self, d, name, email, ts, message="c", *args):
        env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email,
               "GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": email, "GIT_AUTHOR_DATE": f"{ts} +0000", "GIT_COMMITTER_DATE": f"{ts} +0000"}
        subprocess.run(["git", "-C", d, *(args or ("commit", "-q", "--allow-empty", "-m", message))], check=True, capture_output=True, env=env)

    def git(self, d, *args):
        return subprocess.run(["git", "-C", d, *args], check=True, capture_output=True, text=True, env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull}).stdout.strip()

    def test_the_reader_leaves_out_merges_and_bots_and_reads_the_mailmap(self):
        with tempfile.TemporaryDirectory() as d:
            self.git(d, "init", "-q", "-b", "main")
            with open(os.path.join(d, ".mailmap"), "w") as fh:
                fh.write("Ann <ann@new.example> <ann@old.example>\n")
            self.git(d, "add", ".mailmap")
            b = self.BASE
            self.commit(d, "Ann", "ann@old.example", b + 10 * DAY)
            self.commit(d, "Ann", "ann@new.example", b + 20 * DAY)
            self.commit(d, "dependabot[bot]", "dependabot@example.org", b + 25 * DAY)
            self.commit(d, "Bob", "bob@example.org", b + 30 * DAY)
            self.git(d, "switch", "-q", "-c", "side")
            self.commit(d, "Cy", "cy@example.org", b + 35 * DAY)
            self.git(d, "switch", "-q", "main")
            self.commit(d, "M", "m@example.org", b + 40 * DAY, "m", "merge", "-q", "--no-ff", "-m", "merge", "side")
            pin = self.git(d, "rev-parse", "HEAD")
            rows, _ = mf.read_history(d, pin)
            self.assertEqual(len(rows), 5)  # four on main and Cy's, not the merge
            self.assertEqual(sorted({email for _, _, email in rows}), ["ann@new.example", "bob@example.org", "cy@example.org", "dependabot@example.org"])  # the mailmap folded Ann
            result = mf.measure(d, pin)
            self.assertEqual((result["commits_read"], result["bots_left_out"]), (5, 1))
            self.assertEqual(result["main"]["authors_in_window"], 3)  # Ann (one address), Bob and Cy


    def test_an_author_name_that_is_not_utf8_does_not_stop_the_reader(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "-C", d, "init", "-q", "-b", "main"], check=True, capture_output=True)
            stream = (b"commit refs/heads/main\nauthor Ren\xe9 <rene@example.org> 1600000000 +0000\ncommitter Ren\xe9 <rene@example.org> 1600000000 +0000\n"
                      b"data 1\nc\n")  # a Latin-1 name, as old history holds
            subprocess.run(["git", "-C", d, "fast-import", "--quiet"], input=stream, check=True, capture_output=True)
            rows, pin_time = mf.read_history(d, "main")
            self.assertEqual((len(rows), pin_time), (1, 1600000000))
            self.assertEqual(rows[0][2], "rene@example.org")
            self.assertEqual(mf.measure(d, "main")["commits_read"], 1)


if __name__ == "__main__":
    unittest.main()
