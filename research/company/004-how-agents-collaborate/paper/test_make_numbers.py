"""Tests of paper/make_numbers.py. Run: python3 -I paper/test_make_numbers.py"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_numbers as mn  # noqa: E402

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


class Format(unittest.TestCase):
    def test_percentages_ranges_and_thousands(self):
        self.assertEqual(mn.pct(0.8346, 1), "83.5\\%")
        self.assertEqual((mn.pct(0.754, 1), mn.pct(None)), ("75.4\\%", "n/a"))
        self.assertEqual(mn.spread([0.5, 0.52]), "50.0\\% to 52.0\\%")
        self.assertEqual(mn.spread([0.5, 0.5]), "50.0\\%")  # a range of one value is that value
        self.assertEqual(mn.comma(121065), "121{,}065")
        self.assertEqual((mn.yes(True), mn.yes(False)), ("supported", "not supported"))


class OnRecordedData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def load(name):
            return mn.load(DATA, name)
        cls.D = {"kernel": load("kernel-20261220.json"), "fresh": load("kernel-fresh-20261220.json"), "amend2": load("kernel-amendment2-20261220.json"),
                 "planning": load("planning-20261220.json"), "origin": load("origin-20261220.json"), "galvc": load("galvc-enterprise-20261220.json"), "galvc_after": load("galvc-enterprise-after-20261222.json"),
                 "channels": load("channels-20261220.json"), "replay": load("replay-prs-20261220.json")}
        for key, name in (("proofs", "proofs-20261220.txt"), ("tests", "tests-20261220.txt")):
            with open(os.path.join(DATA, name), encoding="utf-8") as fh:
                cls.D[key] = fh.read()
        cls.m, cls.rows = mn.numbers_and_verdicts(cls.D)

    def test_values_that_the_study_reports(self):
        m = self.m
        self.assertEqual((m["Theorems"], m["ProofMutations"], m["TestsRun"], m["TestMutants"]), ("20", "7", "13", "7"))
        self.assertEqual((m["HtenCycles"], m["HtenOf"], m["ElevenTags"], m["Htwelve"]), ("20", "20", "142", "100\\%"))
        self.assertEqual((m["Hfourteen"], m["HfifteenLargest"], m["HfifteenDomain"], m["Hsixteen"], m["Hseventeen"]), ("75.4\\%", "12.0\\%", "gmail.com", "6.1\\%", "82.5\\%"))
        self.assertEqual((m["HfourA"], m["HfourB"], m["ChannelsLinkable"], m["ReplayFound"], m["ReplayRatio"]), ("13.0\\%", "56.4\\%", "2", "145", "1.24"))

    def test_the_verdicts_come_from_the_files_not_from_the_prose(self):
        verdicts = {r[0]: r[2] for r in self.rows}
        self.assertEqual([verdicts[h] for h in ("H1a", "H1b", "H2", "H3", "H2p", "H3p")], ["not supported", "supported", "not supported", "not supported", "supported", "supported"])
        self.assertEqual([verdicts[h] for h in ("H13", "H14", "H15", "H16", "H17")], ["not supported", "supported", "supported", "not supported", "supported"])
        self.assertEqual(len(self.rows), 22)

    def test_the_kernel_table_is_in_cycle_order_with_dashes_where_a_test_was_not_run(self):
        body, cycles = mn.kernel_rows([("registered", self.D["kernel"]), ("fresh", self.D["fresh"]), ("amend2", self.D["amend2"])])
        self.assertEqual([c["to"] for c in cycles], ["v6.18", "v6.19", "v7.0", "v7.1", "v7.2", "v7.3"])
        lines = body.splitlines()
        self.assertEqual(len(lines), 6)
        cells = lines[-1].split(" & ")
        self.assertEqual((cells[5], cells[7], cells[8].replace(" \\\\", "")), ("--", "--", "--"))  # the registered cycles have no amended columns
        self.assertNotIn("--", lines[0])

    def test_the_ranges_over_the_later_cycles(self):
        m = self.m
        self.assertEqual((m["LaterCycles"], m["KtwoP"], m["KthreeP"], m["Keight"]), ("4", "62.8\\% to 66.8\\%", "81.2\\% to 87.3\\%", "99.8\\% to 100.0\\%"))

    def test_h8_needs_every_later_cycle_to_hold(self):
        import copy
        D = copy.deepcopy(self.D)
        D["fresh"]["supported_amended2"]["H8"] = False
        verdicts = {r[0]: r[2] for r in mn.numbers_and_verdicts(D)[1]}
        self.assertEqual(verdicts["H8"], "not supported")
        D = copy.deepcopy(self.D)
        D["amend2"]["supported_amended2"]["H8"] = False
        self.assertEqual({r[0]: r[2] for r in mn.numbers_and_verdicts(D)[1]}["H8"], "not supported")

    def test_h2p_and_h3p_are_judged_separately(self):
        import copy
        D = copy.deepcopy(self.D)
        D["fresh"]["supported_amended"]["H2p"] = False  # H3p still holds in both files
        verdicts = {r[0]: r[2] for r in mn.numbers_and_verdicts(D)[1]}
        self.assertEqual((verdicts["H2p"], verdicts["H3p"]), ("not supported", "supported"))
        D = copy.deepcopy(self.D)
        D["amend2"]["supported_amended"]["H3p"] = False
        verdicts = {r[0]: r[2] for r in mn.numbers_and_verdicts(D)[1]}
        self.assertEqual((verdicts["H2p"], verdicts["H3p"]), ("supported", "not supported"))

    def test_h4p_and_h4q_are_judged_separately_and_need_fifty_merges(self):
        import copy
        verdict = lambda D: tuple({r[0]: r[2] for r in mn.numbers_and_verdicts(D)[1]}[h] for h in ("H4p", "H4q"))  # noqa: E731
        self.assertEqual(verdict(self.D), ("supported", "supported"))
        self.assertEqual((self.m["AfterNaming"], self.m["AfterMerges"], self.m["AfterCards"], self.m["HfourQ"]), ("50", "50", "30", "60\\%"))
        D = copy.deepcopy(self.D)
        D["galvc_after"]["supported_amended"]["H4q"] = False
        self.assertEqual(verdict(D), ("supported", "not supported"))
        D = copy.deepcopy(self.D)
        D["galvc_after"]["supported_amended"]["H4p"] = False
        self.assertEqual(verdict(D), ("not supported", "supported"))
        D = copy.deepcopy(self.D)
        D["galvc_after"]["enough"] = False
        self.assertEqual(verdict(D), ("not supported", "not supported"))

    def test_every_macro_name_is_letters_only(self):
        import re
        out = "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in self.m.items())
        self.assertEqual(len(re.findall(r"\\newcommand\{\\[A-Za-z]+\}", out)), len(self.m))


if __name__ == "__main__":
    unittest.main()
