"""Independent enumeration for small budgets plus checks on realized costs and fallbacks."""
from __future__ import annotations

import importlib.util
import itertools
from pathlib import Path
import unittest


def read(name):
    s = importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


Z = read("report")
A,L,R = Z.A,Z.L,Z.R
Q = read("test_search")


class TestReadout(unittest.TestCase):
    def test_exact_oracle(self):
        for n in range(1,7):
            rows = Q.sample(n,"transfer")
            matrix = [{a:L.summarize(r,a) for a in L.ACTIONS} for r in rows]
            for budget in range(n+1):
                best = max(sum(matrix[i][a]["net"] for i,a in enumerate(plan))
                           for plan in itertools.product(L.ACTIONS,repeat=n) if plan.count("start")==n-budget)
                self.assertEqual(best,A.bound(matrix,budget)["net"])
        zero = [{a:dict(net=1 if a=="start" else -1) for a in L.ACTIONS} for _ in range(4)]
        self.assertEqual(A.bound(zero,2)["net"],0)

    def test_charges(self):
        r = Q.slate(3,"transfer")
        self.assertEqual(L.charge(r,"probe")["tokens"],51)
        self.assertEqual(L.charge(r,"probe")["check_ms"],30)
        self.assertEqual(L.charge(r,"gate")["check_ms"],20)
        r["arms"]["start"]["client"] = "archive"
        self.assertEqual(L.charge(r,"start")["calls"],0)
        self.assertEqual(L.charge(r,"probe")["tokens"],27)
        self.assertEqual(L.charge(r,"probe")["calls"],1)
        r["arms"]["probe"]["candidate"]["binding"] = r["arms"]["start"]["candidate"]["binding"]
        self.assertEqual(L.charge(r,"probe")["check_ms"],20)

    def test_probe_as_rule(self):
        r = Q.slate(0,"transfer")
        # Original passes everything. The revision passes the gate but breaks both other checks.
        r["arms"]["start"]["checks"]["audit"]["admitted"] = True
        for k in ["probe","audit"]:
            r["arms"]["gate"]["checks"][k].update(admitted=False,outcomes=["failed"])
        c = A.augmented(r,"gate",{})
        self.assertEqual((c["net"],c["new_net"],c["new_saved"],c["new_block"]),(-1,1,1,0))
        r["arms"]["start"]["checks"]["probe"]["admitted"] = False
        c = A.augmented(r,"gate",{})
        self.assertEqual((c["new_net"],c["new_saved"],c["new_block"]),(0,1,1))
        r["arms"]["gate"]["checks"]["audit"]["admitted"] = True
        c = A.augmented(r,"gate",{})
        self.assertEqual((c["net"],c["strict_net"],c["new_net"],c["new_lost"]),(1,-1,0,1))

    def test_full(self):
        fit,dev = Q.sample(22,"fit"),Q.sample(9,"select")
        run,_ = R.fit_seed(6,fit,dev)
        lock = dict(fixed=R.constants(fit,dev),runs=[run]*len(R.SEEDS))
        for n in (5,6,17):
            rows = Q.sample(n,"transfer")
            panel = Z.check_panel(A.panel(rows,lock,{}))
            for v in panel["matched"].values():
                self.assertEqual(v["calls"],n+n//2)
            for v in panel["caps"]["policies"].values():
                self.assertLessEqual(v["maximum"],panel["caps"]["cap"])
            for key,c in panel["contrasts"].items():
                if key!="constant":
                    self.assertEqual(c["sign_flips"]["patterns"],8)
            self.assertEqual(panel["common"]["pairs"],len(R.SEEDS)*R.ANCHORS)
            self.assertEqual(panel["common"]["policies"]["untouched"]["revised"],n//2)
            self.assertEqual(panel["universal"]["probe"]["calls"],2*n)

    def test_case_family(self):
        self.assertEqual(Z.X.family("tests/a.py::Test::foo[bar]"),"tests/a.py::Test::foo")
        self.assertNotEqual(Z.X.family("tests/a.py::foo[bar]"),Z.X.family("tests/b.py::foo[bar]"))
        c = Z.X.pin(Z.T.load(Z.X.PIN))
        self.assertEqual(sum(x["pool"] for x in c.values()),643)
        self.assertEqual(sum(len(x["indices"]) for x in c.values() if x["state"]=="ready"),524)


if __name__ == "__main__":
    unittest.main()
