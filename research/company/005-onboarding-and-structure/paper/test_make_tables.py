"""Tests of paper/make_tables.py. Run: python3 -I paper/test_make_tables.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_tables as mt  # noqa: E402


class Format(unittest.TestCase):
    def test_numbers_and_percentages(self):
        self.assertEqual((mt.num(0.41549, 3), mt.num(None), mt.num(0.3)), ("0.415", "n/a", "0.30"))
        self.assertEqual((mt.pct(0.958333, 1), mt.pct(0.5, 0), mt.pct(None)), ("95.8\\%", "50\\%", "n/a"))

    def test_latex_special_characters_are_escaped(self):
        self.assertEqual(mt.tex("a_b & c % d # e"), "a\\_b \\& c \\% d \\# e")


def record(name, stratum, count, arrival, ret, cohort, conc):
    return {"name": name, "stratum": stratum, "count": count, "flow": {"arrival": arrival, "return_rate": ret, "cohort": cohort, "concentration": conc}}


class Rows(unittest.TestCase):
    def test_the_project_rows_are_sorted_by_stratum_then_name_and_one_line_each(self):
        rows = mt.project_rows([record("zed", "A", 3, 0.5, None, 4, 0.9), record("amy", "B", 5, 0.25, 0.3, 30, 0.6), record("bob", "A", 1, 1.0, 0.1234, 25, 0.5)]).splitlines()
        self.assertEqual([r.split(" & ")[0] for r in rows], ["bob", "zed", "amy"])
        self.assertEqual(rows[0], "bob & A & 1 & 100\\% & 0.12 & 25 & 50\\% \\\\")
        self.assertIn("n/a", rows[1])

    def test_a_name_with_an_underscore_is_escaped(self):
        self.assertIn("a\\_b", mt.project_rows([record("a_b", "C", 1, 0.5, 0.5, 20, 0.5)]))

    def test_the_numbers_file_has_one_macro_for_each_number_and_no_digits_in_names(self):
        import re
        res = {"H1": {"readme_and_license": .9583, "contributing": .79, "conduct": .5, "owners": .46, "environment": .58}, "H2": {"rho": .415, "interval95": [.017, .739], "projects": 22},
               "H3": {"median_return_rate": .3}, "H4": {"share_with_top_tenth_at_least_half": .958}, "H5": {"median_count_A": 4.5, "median_count_D": 3.5}, "count_median": 4.0}
        s = {"H2": {"rho": .493, "interval95": [.093, .783]}, "H1": {"conduct": .54, "owners": .5}, "H5": {"median_count_A": 6.0, "median_count_D": 3.5}, "H3": {"median_return_rate": .319}}
        var = {"S1_deeper": s, "S3_addresses_folded": {"H2": {"rho": .409}, "H3": {"median_return_rate": .319}}}
        gal = {"public_main": {"count": 1}, "public_with_open_prs": {"count": 5}, "closed_monorepo": {"count": 4}}
        after = {"public_with_open_prs": {"count": 6}}
        recs = [record("linux", "A", 4, .54, .59, 2203, .68), record("rg", "C", 2, .93, .06, 25, .8), record("pg", "A", 4, 0.0, None, 2, .3), record("half", "B", 3, 0.5, .2, 30, .5)]
        out = mt.numbers(recs, res, var, gal, after)
        names = re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", out)
        self.assertEqual(len(names), len(out.strip().splitlines()))
        self.assertIn("\\newcommand{\\KernelReturn}{0.59}", out)
        self.assertIn("\\newcommand{\\ArrivalAbove}{2}", out)  # 0.54 and 0.93 are above half; 0.5 exactly and 0.0 are not
        self.assertIn("\\newcommand{\\ReturnMinName}{rg}", out)


if __name__ == "__main__":
    unittest.main()
