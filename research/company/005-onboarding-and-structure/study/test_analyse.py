"""Tests of study/analyse.py. Run: python3 -I study/test_analyse.py"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse as an  # noqa: E402

NAMES = ("contributing", "conduct", "owners", "governance", "environment", "templates", "architecture", "security", "first_contribution_phrase")
FOUR = ("contributing", "conduct", "owners", "environment")


def setUpModule():
    an.BOOTSTRAP = 200  # the real run uses 10,000; the tests only need the code path


def rec(stratum="A", count=5, readme=True, license=True, ret=0.3, conc=0.7, have=FOUR):
    return {"stratum": stratum, "count": count, "readme": readme, "license": license, "artifacts": {n: (n if n in have else None) for n in NAMES},
            "flow": {"return_rate": ret, "concentration": conc}}


def corpus():
    """24 projects, six in each stratum, built to satisfy every hypothesis."""
    out = []
    for i in range(24):
        stratum = "ABCD"[i // 6]
        count = 6 if stratum == "A" else 4 if stratum == "D" else 5
        out.append(rec(stratum, count=count, ret=0.05 * count + 0.001 * i))  # more written down, more come back
    return out


class Ranks(unittest.TestCase):
    def test_ties_get_the_average_rank(self):
        self.assertEqual(an.ranks([10, 20, 20, 30]), [1, 2.5, 2.5, 4])
        self.assertEqual(an.ranks([3, 1, 2]), [3, 1, 2])
        self.assertEqual(an.ranks([5, 5, 5]), [2, 2, 2])


class Spearman(unittest.TestCase):
    def test_perfect_and_reversed_and_monotone(self):
        self.assertAlmostEqual(an.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(an.spearman([1, 2, 3, 4], [40, 30, 20, 10]), -1.0)
        self.assertAlmostEqual(an.spearman([1, 2, 3, 4], [1, 8, 27, 1000]), 1.0)

    def test_a_worked_example_with_a_tie(self):
        self.assertAlmostEqual(an.spearman([1, 2, 3, 4, 5], [5, 6, 7, 8, 7]), 8 / math.sqrt(95), places=9)

    def test_no_variation_or_too_few_points_gives_nothing(self):
        self.assertIsNone(an.spearman([1, 2, 3], [4, 4, 4]))
        self.assertIsNone(an.spearman([1, 2], [3, 4]))


class Bootstrap(unittest.TestCase):
    def test_same_seed_same_interval_and_it_brackets_a_strong_correlation(self):
        xs = list(range(1, 25))
        ys = [x + (3 if x % 3 == 0 else -2 if x % 4 == 0 else 0) for x in xs]
        a, b = an.bootstrap_interval(xs, ys, n=2000), an.bootstrap_interval(xs, ys, n=2000)
        self.assertEqual(a, b)
        rho = an.spearman(xs, ys)
        self.assertLessEqual(a[0], rho)
        self.assertGreaterEqual(a[1], rho)
        self.assertGreater(a[0], 0.8)

    def test_a_different_seed_gives_a_different_interval(self):
        xs = list(range(1, 25))
        ys = [(x * 7) % 11 for x in xs]
        self.assertNotEqual(an.bootstrap_interval(xs, ys, n=500, seed=5), an.bootstrap_interval(xs, ys, n=500, seed=6))

    def test_constant_data_has_no_interval(self):
        self.assertIsNone(an.bootstrap_interval([1, 2, 3, 4], [1, 1, 1, 1], n=100))


class Percentiles(unittest.TestCase):
    def test_the_central_95_percent(self):
        stats = [i / 1000 for i in range(1000)]
        self.assertEqual(an.percentile_interval(stats), (0.025, 0.974))
        self.assertEqual(an.percentile_interval([float(i) for i in range(40)]), (1.0, 38.0))


class Hypotheses(unittest.TestCase):
    def verdicts(self, records):
        r = an.evaluate(records)
        return [r[h]["supported"] for h in ("H1", "H2", "H3", "H4", "H5")]

    def test_a_corpus_built_to_satisfy_everything_does(self):
        self.assertEqual(self.verdicts(corpus()), [True] * 5)

    def test_h1_readme_and_licence_need_95_percent(self):
        self.assertFalse(an.evaluate([rec(readme=i > 1) for i in range(24)])["H1"]["supported"])  # 22 of 24 = 0.917
        self.assertTrue(an.evaluate([rec(license=i > 0) for i in range(24)])["H1"]["supported"])  # 23 of 24 = 0.958

    def test_h1_a_guide_needs_85_percent(self):
        none = [rec(have=("conduct", "owners", "environment")) for _ in range(24)]
        self.assertFalse(an.evaluate(none)["H1"]["supported"])
        three_short = [rec(have=FOUR if i >= 3 else ("conduct", "owners", "environment")) for i in range(24)]  # 21 of 24 = 0.875
        self.assertTrue(an.evaluate(three_short)["H1"]["supported"])
        four_short = [rec(have=FOUR if i >= 4 else ("conduct", "owners", "environment")) for i in range(24)]  # 20 of 24 = 0.833
        self.assertFalse(an.evaluate(four_short)["H1"]["supported"])

    def test_h1_thresholds_are_inclusive(self):
        keep = lambda drop: tuple(n for n in FOUR if n != drop)  # noqa: E731
        self.assertTrue(an.evaluate([rec(readme=i != 0) for i in range(20)])["H1"]["supported"])  # 19 of 20 = 0.95 exactly
        self.assertFalse(an.evaluate([rec(readme=i > 1) for i in range(20)])["H1"]["supported"])  # 18 of 20 = 0.90
        self.assertTrue(an.evaluate([rec(have=keep("contributing") if i < 3 else FOUR) for i in range(20)])["H1"]["supported"])  # 17 of 20 = 0.85 exactly
        self.assertFalse(an.evaluate([rec(have=keep("contributing") if i < 4 else FOUR) for i in range(20)])["H1"]["supported"])  # 16 of 20 = 0.80
        self.assertTrue(an.evaluate([rec(have=keep("conduct") if i < 8 else FOUR) for i in range(20)])["H1"]["supported"])  # 12 of 20 = 0.60 exactly
        self.assertFalse(an.evaluate([rec(have=keep("conduct") if i < 9 else FOUR) for i in range(20)])["H1"]["supported"])  # 11 of 20 = 0.55

    def test_h1_conduct_owners_and_environment_each_need_60_percent(self):
        for dropped in ("conduct", "owners", "environment"):
            keep = tuple(n for n in FOUR if n != dropped)
            fewer = [rec(have=keep if i < 10 else FOUR) for i in range(24)]  # 14 of 24 = 0.583
            self.assertFalse(an.evaluate(fewer)["H1"]["supported"], dropped)
            enough = [rec(have=keep if i < 9 else FOUR) for i in range(24)]  # 15 of 24 = 0.625
            self.assertTrue(an.evaluate(enough)["H1"]["supported"], dropped)

    def test_h2_needs_at_least_plus_040_and_ignores_small_cohorts(self):
        weak = [rec(count=c, ret=0.3 if c % 2 else 0.2) for c in [1, 2, 3, 4, 5, 6] * 4]
        r = an.evaluate(weak)["H2"]
        self.assertEqual((r["projects"], r["supported"]), (24, False))
        small = [rec(count=i % 9, ret=None) for i in range(24)]
        r = an.evaluate(small)["H2"]
        self.assertEqual((r["projects"], r["rho"], r["supported"]), (0, None, False))
        reversed_ = [rec(count=9 - i // 3, ret=0.05 * (i // 3 + 1)) for i in range(24)]
        self.assertFalse(an.evaluate(reversed_)["H2"]["supported"])

    def test_h2_a_positive_correlation_below_040_is_not_enough(self):
        ys = [3, 4, 24, 17, 1, 11, 9, 12, 18, 10, 8, 14, 16, 5, 6, 13, 15, 20, 2, 22, 21, 23, 7, 19]  # rho 0.332 with 1..24
        self.assertAlmostEqual(an.spearman(list(range(1, 25)), ys), 0.3322, places=3)
        records = [rec(count=i + 1, ret=0.01 * y) for i, y in enumerate(ys)]
        r = an.evaluate(records)["H2"]
        self.assertEqual((r["projects"], r["supported"]), (24, False))
        self.assertGreater(r["rho"], 0.3)

    def test_h3_median_at_most_040(self):
        self.assertTrue(an.evaluate([rec(ret=0.40) for _ in range(24)])["H3"]["supported"])
        self.assertFalse(an.evaluate([rec(ret=0.41) for _ in range(24)])["H3"]["supported"])

    def test_h4_ninety_percent_of_projects_at_half_or_more(self):
        self.assertTrue(an.evaluate([rec(conc=0.5 if i < 22 else 0.4) for i in range(24)])["H4"]["supported"])  # 22 of 24 = 0.9167
        self.assertFalse(an.evaluate([rec(conc=0.5 if i < 21 else 0.4) for i in range(24)])["H4"]["supported"])  # 21 of 24 = 0.875
        self.assertTrue(an.evaluate([rec(conc=0.5) for _ in range(24)])["H4"]["supported"])  # exactly half counts

    def test_h5_the_gap_between_the_medians_is_at_least_two(self):
        mk = lambda a, d: [rec("A", a) for _ in range(6)] + [rec("D", d) for _ in range(6)]  # noqa: E731
        self.assertTrue(an.evaluate(mk(6, 4))["H5"]["supported"])
        self.assertFalse(an.evaluate(mk(6, 5))["H5"]["supported"])
        self.assertFalse(an.evaluate(mk(4, 6))["H5"]["supported"])
        r = an.evaluate([rec("A", 6) for _ in range(6)])["H5"]  # no stratum D at all: not supported, no crash
        self.assertEqual((r["median_count_D"], r["supported"]), (None, False))


class Variants(unittest.TestCase):
    def named(self, name, **kw):
        r = rec(**kw)
        r["name"] = name
        r["sensitivity_local_part"] = dict(r["flow"])
        return r

    def corpus20(self, have, **kw):
        return [self.named(f"p{i}", have=have, **kw) for i in range(20)]

    def test_s1_a_deeper_artifact_can_turn_h1(self):
        fewer = ("contributing", "environment")  # conduct and owners are missing by the registered rule
        records = self.corpus20(fewer)
        elsewhere = [{"name": r["name"], "elsewhere": {"contributing": None, "conduct": f"docs/{r['name']}/code-of-conduct.rst", "owners": "MAINTAINERS",
                                                       "governance": None, "security": None, "architecture": None}} for r in records]
        v = an.variants(records, elsewhere)
        self.assertFalse(v["registered"]["H1"]["supported"])
        self.assertTrue(v["S1_deeper"]["H1"]["supported"])
        self.assertEqual(v["S1_deeper"]["verdict_changes"]["H1"], [False, True])

    def test_s1_only_the_six_named_artifacts_are_widened(self):
        records = self.corpus20(("contributing",))
        elsewhere = [{"name": r["name"], "elsewhere": {"environment": "x/Makefile", "templates": "x", "first_contribution_phrase": "x", "contributing": None}} for r in records]
        widened = an.with_deeper(records, elsewhere)
        self.assertIsNone(widened[0]["artifacts"]["environment"])
        self.assertEqual(widened[0]["count"], 1)

    def test_s1_a_count_is_recomputed_not_copied(self):
        records = [self.named("a", have=("contributing",), count=99)]
        out = an.with_deeper(records, [{"name": "a", "elsewhere": {"conduct": "d/CONDUCT.md"}}])
        self.assertEqual(out[0]["count"], 2)

    def test_s2_leaves_the_two_committer_authored_projects_out(self):
        records = [self.named(n, ret=0.9) for n in ("postgresql", "httpd")] + [self.named(f"q{i}", ret=0.1) for i in range(22)]
        elsewhere = [{"name": r["name"], "elsewhere": {}} for r in records]
        v = an.variants(records, elsewhere)
        self.assertEqual(v["S2_committers_left_out"]["projects"], 22)
        self.assertEqual(v["registered"]["projects"], 24)

    def test_s3_reads_the_folded_flow(self):
        records = [self.named(f"p{i}", ret=0.1) for i in range(24)]
        for r in records:
            r["sensitivity_local_part"] = {"return_rate": 0.9, "concentration": 0.1}
        v = an.variants(records, [{"name": r["name"], "elsewhere": {}} for r in records])
        self.assertTrue(v["registered"]["H3"]["supported"])
        self.assertFalse(v["S3_addresses_folded"]["H3"]["supported"])
        self.assertFalse(v["S3_addresses_folded"]["H4"]["supported"])
        self.assertIn("H3", v["S3_addresses_folded"]["verdict_changes"])


if __name__ == "__main__":
    unittest.main()
