"""Redraw diagnostics on controlled three-way response tables."""
from copy import deepcopy
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("draws", Path(__file__).with_name("draws.py"))
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
mock = D.T.R.P.load("test_search")


def trial():
    first = mock.slate(2,"transfer")
    for a,x in first["arms"].items():
        x.update(prompt_digest=a,response_digest=a)
        for check in x["checks"].values():
            check.update(admitted=True,state="pass",outcomes=["passed"])
    return [[deepcopy(first)] for _ in range(3)]


class TestDraws(unittest.TestCase):
    def test_all_constant(self):
        x = D.summarize(trial())
        self.assertEqual(x["counts"]["responsive_0"],1)
        self.assertEqual(x["counts"]["review_spread_0"],3)
        for z in x["by_action"].values():
            self.assertEqual(z["same_reply"],3)
            self.assertEqual(z["absolute_run_gap"],0)
            self.assertEqual(z["absolute_decision_gap"],0)

    def test_different_reply(self):
        rows = trial()
        rare = rows[1][0]["arms"]["review"]
        rare["response_digest"] = "new reply"
        rare["checks"]["audit"].update(admitted=False,state="fail",outcomes=["failed"])
        x = D.summarize(rows)
        z = x["by_action"]["review"]
        self.assertEqual(x["counts"]["responsive_1"],1)
        self.assertEqual(x["counts"]["review_spread_2"],1)
        self.assertEqual(z["same_reply"],1)
        self.assertEqual(z["same_prompt"],3)
        self.assertEqual(z["absolute_run_gap"],4)
        self.assertEqual(z["absolute_decision_gap"],2)
        self.assertEqual(z["net_vs_keep"],-2)

    def test_changed_gate(self):
        rows = trial()
        rows[1][0]["arms"]["start"]["checks"]["gate"].update(admitted=False,state="fail",outcomes=["failed"])
        x = D.summarize(rows)
        for k in ("changed_admission","changed_receipt","changed_initial_utility","responsive_1"):
            self.assertEqual(x["counts"][k],1)
        self.assertEqual(x["counts"]["changed_review_choice"],0)

    def test_no_substitution(self):
        for field in ("task","prompt_digest"):
            x = trial()
            where = x[1][0] if field=="task" else x[1][0]["arms"]["start"]
            where[field] = "altered"
            with self.assertRaises(AssertionError):
                D.summarize(x)
        with self.assertRaises(ValueError):
            D.offline(1,"table",[])

    def test_immutable_primary(self):
        a,b,c = map(D.reader,D.PASSES)
        self.assertEqual(a.T.DATA,D.T.DATA)
        self.assertEqual(len({r.T.DATA for r in (a,b,c)}),3)
        self.assertTrue(all(r.L.C.LOCK==D.L.C.LOCK for r in (a,b,c)))


if __name__=="__main__":
    unittest.main()
