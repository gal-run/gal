"""Regressions independent of the archived results."""
import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from experiment import budget, peaks, place, shares, enumeration


class Limits(unittest.TestCase):
    def test_delayed_return(self):
        self.assertEqual(budget(24, 8, 3, 1, 2), 19, "loan exceeds the safe amount")
        self.assertEqual(budget(24, 8, 3, 1, 1), 20)
        self.assertEqual(budget(24, 8, 3, 1, 0), 21)

    def test_eligibility(self):
        self.assertEqual(place(3, 3, 1, "A"), (20, 26, False), "counted ineligible capacity")
        self.assertEqual(place(3, 3, 1, "AB"), (40, 46, True))
        self.assertEqual(place(3, 3, 2, "AB"), (38, 44, False))
        with self.assertRaises(ValueError):
            place(3, 3, 1, "any")

    def test_paths_without_pruning(self):
        # Explicitly enumerate every continuation in a separate, smaller grid.
        for p in range(4):
            for x, g, h in itertools.product(range(p+1), range(4), range(4)):
                reach = set()
                for suffix in itertools.product(range(p+1), repeat=h):
                    path = (x,) + suffix
                    if all(b-a <= g for a, b in zip(path, suffix)):
                        reach.add(max(path))
                self.assertEqual(set(peaks(p, x, g, h)), reach)
                loan = budget(5, p, x, g, h)
                self.assertTrue(all(z + loan <= 5 for z in reach))
                self.assertTrue(any(z + loan+1 > 5 for z in reach))

    def test_limits(self):
        self.assertEqual(budget(24, 8, 3, 0, 99), 21)
        self.assertEqual(budget(24, 8, 8, 5, 99), 16)
        self.assertEqual(budget(8, 8, 8, 0, 2), 0)
        self.assertEqual(budget(0, 0, 0, 0, 0), 0)
        self.assertEqual(budget(24, 8, 3, 1, 100), 16)
        for x in range(9):
            values = [budget(24, 8, x, 1, h) for h in range(12)]
            self.assertEqual(values, sorted(values, reverse=True))

    def test_missing_and_invalid(self):
        for i in range(6):
            args = [24, 8, 3, 1, 1, 0]
            args[i] = None
            self.assertIsNone(budget(*args))
        for args in [(1,2,1,1,1), (8,6,7,1,1), (8,6,3,-1,1), (8,6,3,1,True)]:
            with self.assertRaises(ValueError):
                budget(*args)
        for i in range(3):
            observed = [3, 3, 1]
            observed[i] = None
            for mask in ("A", "AB"):
                self.assertIsNone(place(*observed, mask))

    def test_last_place(self):
        # Either ordering awards the last place once. Two decisions made
        # against the very same balance would overdraw it.
        for order in itertools.permutations(("first", "second")):
            held, grants = 19, {}
            for claimant in order:
                grants[claimant] = min(1, budget(24, 8, 3, 1, 1, held))
                held += grants[claimant]
            self.assertEqual((grants[order[0]], grants[order[1]], held), (1, 0, 20))
        stale = [budget(24, 8, 3, 1, 1, 19) for _ in range(2)]
        self.assertEqual(stale, [1, 1])
        self.assertGreater(19 + sum(stale) + 4, 24)
        self.assertEqual(budget(24, 8, 3, 1, 1, 20), 0)
        with self.assertRaisesRegex(ValueError, "old loan"):
            budget(24, 8, 3, 1, 1, 21)

    def test_credit(self):
        self.assertEqual(shares([(20,20), (20,16)]), (36,40,True))
        self.assertEqual(shares([(20,21), (20,15)]), (35,40,False))
        self.assertIsNone(shares([]))
        self.assertIsNone(shares([(0,10)]))
        self.assertIsNone(shares([(3,None)]))

    def test_joint_region(self):
        for h, a, b in itertools.product(range(1, 20), range(9), range(9)):
            self.assertEqual(place(a, b, h, "AB")[2], h == 1 and a+b <= 6)
            self.assertFalse(place(a, b, h, "A")[2])

    def test_accounting(self):
        traces, pairs, _, totals = enumeration()
        self.assertEqual(len(pairs), 2*4*9*9)
        self.assertEqual(len(traces), 4*(17+24+35+45))
        self.assertEqual([s["eligibility"]["AB"]["joint"] for s in totals],
                         [sum(range(1, 8)), 0, 0, 0])
        for h,x,z,path,policy,loan,excess,missed in traces:
            self.assertEqual(loan+missed-excess, 24-z)
            self.assertEqual(len(path.split()), h+1)
            if policy != "idle":
                self.assertEqual(excess, 0)
            if policy == "hindsight":
                self.assertEqual(missed, 0)
            if policy == "fixed":
                self.assertEqual(loan, 16)
            if policy == "idle":
                self.assertEqual(excess, z-x)


if __name__ == "__main__":
    unittest.main(verbosity=2)
