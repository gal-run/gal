"""Synthetic outcomes only. Audit the separation and both levels of optimization."""
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("freeze", Path(__file__).with_name("freeze.py"))
Z = importlib.util.module_from_spec(spec)
spec.loader.exec_module(Z)
R, L, T = Z.R, Z.L, Z.T


def slate(i, phase):
    def record(a,n):
        yes = (i+n)%6 != 1
        passed = (i*(n+1)+n)%7 > 1
        def check(ok):
            return dict(admitted=ok, feature=i%2,regression=3, outcomes=["passed" if ok else "failed"],
                        seconds=.01,state="pass" if ok else "fail")
        return dict(client="codex",seconds=1.,usage=dict(input_tokens=20+n,output_tokens=4,cached_input_tokens=5),
                    arm=a,candidate=dict(code="valid",count=i%3+1, files=1+i%2,
                                         added=i%7,removed=i%8,binding=str(n)),
                    checks=dict(gate=check(yes),audit=check(passed),probe=check(i%2==0)))
    return dict(task=phase+str(i),phase=phase,repo="example"+str(i%3),origin="live",
                modules=i%3+1,issue_chars=i*90,context_chars=i*700,
                arms={a:record(a,n) for n,a in enumerate(L.ACTIONS)})


def sample(n,phase):
    return [slate(i,phase) for i in range(n)]


class TestSearch(unittest.TestCase):
    def test_observable(self):
        r = slate(6,"fit")
        other = copy.deepcopy(r)
        for k in R.ARMS:
            del other["arms"][k]
        for label in ("probe","audit"):
            del other["arms"]["start"]["checks"][label]
        self.assertEqual(L.observe(r),L.observe(other))
        self.assertEqual(R.observations([r]),R.observations([other]))
        with self.assertRaises(ValueError):
            R.Surface(sample(6,"transfer"),"transfer")
        with self.assertRaises(ValueError):
            R.statistics(R.Surface(sample(6,"select"),"select"))

    def test_quota(self):
        for n in (1,2,3,7,9,12,36):
            obs = R.observations(sample(n,"fit"))
            for a in R.ARMS:
                choices = R.decisions(R.anchor(a),obs)
                self.assertEqual(choices.count(a),n//2)
                self.assertEqual(choices.count("start"),n-n//2)
                if n>1:
                    self.assertTrue(all(not obs[0][j][1] or obs[0][i][1]
                                        for i,act in enumerate(choices) if act!="start"
                                        for j,b in enumerate(choices) if b=="start"))

    def test_payout(self):
        r = slate(0,"fit")
        self.assertEqual(L.utility(r,"start"),-1)
        self.assertIs(L.delivered(r,"review"),r["arms"]["start"])
        self.assertEqual(L.charge(r,"probe")["tokens"],51)
        self.assertEqual(L.charge(r,"gate")["calls"],2)
        r["arms"]["start"]["checks"]["gate"]["admitted"] = False
        self.assertEqual(L.utility(r,"review"),0)
        self.assertEqual(L.utility(r,"probe"),1)
        r["arms"]["probe"]["checks"]["audit"].update(admitted=False,outcomes=["missing"],state="incomplete")
        self.assertEqual(L.classify(L.delivered(r,"probe")),"unresolved")
        self.assertEqual(L.utility(r,"probe"),-1)

    def test_grammar(self):
        g = R.rng("bounds")
        x = R.START
        seen = set()
        for _ in range(1000):
            x = R.rewrite(x,R.instructions(g))
            seen.add(x)
            self.assertLessEqual(R.height(x),R.HEIGHT)
            self.assertLessEqual(R.nodes(x),2**(R.HEIGHT+1)-1)
            self.assertLessEqual(abs(R.evaluate(x,(-128,128,0,64,-1,64))),R.BOUND)
        self.assertGreater(len(seen),150)
        self.assertEqual(R.trunc(-1,64),0)
        self.assertEqual(R.apply_op("mul",64,32),32)

    def test_parent_bias(self):
        tr = R.Surface(sample(25,"fit"),"fit")
        stats = R.statistics(tr)
        g = R.rng("test bank")
        for _ in range(25):
            bank = R.bank(stats,g)
            parent = R.choose("gain",bank)
            script = tuple(R.instructions(g) for _ in range(R.CHOICES))
            get = lambda p:R.choose(p,bank)
            a = R.offer("gain",bank,script,0,"recursive",get)[2]
            b = R.offer("gain",bank,script,0,"independent",get)[2]
            self.assertEqual(a["menu"],b["menu"])
            self.assertTrue(0 <= a["gap"] <= b["gap"])
            if a["exact_copy"]:
                self.assertEqual(a["gap"],0)
            val = sum(m[k][1][0] for k,m in zip(parent,bank))
            for v in ("noise","cover","way","one"):
                total = sum(m[k][1][0] for k,m in zip(get(v),bank))
                self.assertLessEqual(total,val)

    def test_two_levels(self):
        fit,sel = sample(30,"fit"), sample(9,"select")
        a,trace = R.fit_seed(0,fit,sel)
        b,_ = R.fit_seed(0,fit,sel)
        self.assertEqual(a,b)
        self.assertEqual(len(a["anchors"]),R.ANCHORS)
        for name,rows in trace.items():
            self.assertEqual(len(rows),R.SLOTS)
            self.assertEqual(a["chosen"][name]["slot"],R.choose_best(rows))
            self.assertEqual(len(rows[0]["curve"]),R.STEPS+1)
            self.assertTrue(all(sorted(q["curve"])==q["curve"] for q in rows))
            if name in R.PROGRAMS:
                self.assertTrue(all(q["curve"][0]==rows[0]["curve"][0] for q in rows))
        for anchor in a["anchors"]:
            for name in ("original",)+R.PROGRAMS:
                self.assertEqual(anchor["untouched"]["fit"],anchor[name]["curve"][0])
        # Selection changes cannot affect any fitting proposals or acceptance decisions.
        c,other = R.fit_seed(0,fit,sample(17,"select"))
        for method in trace:
            for x,y in zip(trace[method],other[method],strict=True):
                self.assertEqual(x | {"select":0},y | {"select":0})

    def test_budget(self):
        for name in R.METHODS:
            tr = R.Surface(sample(8,"fit"),"fit")
            de = R.Surface(sample(6,"select"),"select")
            R.search(2,name,tr,de)
            self.assertEqual(tr.evals,R.SLOTS*(1+R.STEPS))
            self.assertEqual(de.evals,R.SLOTS)


if __name__ == "__main__":
    unittest.main()
