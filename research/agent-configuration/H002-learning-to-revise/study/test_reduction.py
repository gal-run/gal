"""Tests of the post hoc finite-input reduction, including an interaction it must reject."""
from collections import Counter
import importlib.util
from itertools import product
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location("reduction",Path(__file__).with_name("reduction.py"))
R=importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


class CheckReduction(unittest.TestCase):
    def test_linked_and_unused_blocks(self):
        # Two affected issues share the block for A. Its exceptional passes are different.
        changes={0:{"singleton":1},2:{"singleton":3},4:{"singleton":1}}
        blocks=list("ABACDC")
        brute=Counter()
        for x,y,z,t in product(range(1,4),repeat=4):
            brute[int(x==1),int(x==3),int(t==1)]+=1
        self.assertEqual(R.assignments(changes,blocks),brute)
        self.assertEqual(brute[1,1,0],0)
        self.assertEqual(brute[1,0,0],18)

    def test_interaction_invalidates_affine_formula(self):
        states={(a,b):{"decision":{"recursive":a+b,"control":1}} for a,b in product(range(2),repeat=2)}
        self.assertEqual(R.certificate(states,"decision","control"),
                         dict(intercept=-1,coefficients=[1,1],minimum=-1,maximum=1))
        states[1,1]["decision"]["recursive"]-=1
        with self.assertRaises(AssertionError):
            R.certificate(states,"decision","control")

    def test_complete_issue_distributions(self):
        result=R.compute()
        schemes=result["schemes"]
        self.assertEqual(result["states"],16)
        self.assertEqual(schemes["issue"]["multiplicity"],3**32)
        for name,n in [("batch",3),("repository",243),("issue",81)]:
            hist=schemes[name]["frequencies"]
            for group in hist.values():
                for dist in group.values():
                    self.assertEqual(sum(dist.values()),n)
            self.assertEqual(max(map(int,hist["endpoint"]["independent"])),0)
            self.assertLess(max(map(int,hist["endpoint"]["constant"])),0)
            self.assertGreater(min(map(int,hist["fresh"]["independent"])),0)
            self.assertGreater(min(map(int,hist["fresh"]["original"])),0)
            self.assertLess(max(map(int,hist["fresh"]["untouched"])),0)
        self.assertEqual(schemes["issue"]["frequencies"]["endpoint"]["independent"],
                         {"-4":9,"-2":36,"0":36})


if __name__=="__main__":
    unittest.main()
