"""Unit and negative tests for structured transfer and minimum separating tests."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equivalence as E
import sensitivity as S
import physical as P


class Transfer(unittest.TestCase):
    def test_scope_and_bijection(self):
        self.assertEqual(E.plan(1, 4, ["0"], ["2"]), "--0----")
        self.assertIsNone(E.plan(1, 8, ["0"], ["3"]))
        self.assertIsNone(E.plan(1, 3, ["0"], ["1"]))
        self.assertIsNone(E.plan(3, 3, ["00"], ["01"]))
        self.assertIsNone(E.plan(3, 3, ["01"], ["00"]))
        self.assertIsNone(E.plan(3, 3, ["0", "1"], ["0", "0"]))
        self.assertIsNone(E.plan(3, 3, ["01"], ["0"]))

    def test_invisible_files_and_an_empty_source(self):
        self.assertEqual(E.plan(7, 7, ["0"], ["1"]), "102----")
        self.assertEqual(E.plan(7, 0, [""], [""]), "-------")
        self.assertFalse(P.renamed("-1--4--"))
        self.assertTrue(P.renamed("2---4--"))
        self.assertEqual(P.mask("2---4--"), 17)

    def test_presence_and_order(self):
        m = E.compare([("02", "")], [("20", "")], [0])
        self.assertEqual((m["exact"], m["same_content"], m["both_empty"]), (0, 1, 0))
        m = E.compare([("", "")], [("", "")], [0])
        self.assertEqual((m["exact"], m["both_empty"]), (1, 1))

    def test_witness(self):
        tables = E.measured()
        self.assertEqual([tables[m][36][2] for m in E.PROFILES], ["5", "25", "", "", "2", ""])
        self.assertEqual(len(E.classes(tables)), 4)

    def test_multiplicity_and_erasure(self):
        t = {"a": {k: "x" for k in range(4)}, "b": {k: "y" for k in range(4)}}
        self.assertEqual(S.suites(t, 2)["count"], 6)
        self.assertFalse(S.suites(t, 5)["possible"])

    def test_disjoint_separations_are_a_lower_bound(self):
        raw = E.R.observations(E.R.load())
        info = json.loads(S.OUTPUT.read_text())
        for atomic, name in [(False, "extended_layout"), (True, "extended_query")]:
            witnesses = []
            for a, b in (("pi", "vibe"), ("vibe", "gemini"), ("kimi", "vibe")):
                cells = {(s, j) for s, j in E.L.cases() if raw[a][s][j] != raw[b][s][j]}
                witnesses.append(cells if atomic else {x[0] for x in cells})
            self.assertEqual(len(set.union(*witnesses)), sum(map(len, witnesses)))
            for result in info[name]:
                d = result["distance"]
                self.assertEqual(result["possible"], min(map(len, witnesses)) >= d)
                if result["possible"]:
                    self.assertEqual(result["size"], 3*d)
                    self.assertGreaterEqual(result["achieved"], d)


if __name__ == "__main__":
    assert __debug__
    unittest.main()
