"""Regressions independent of the exhaustive tables. Python standard library only."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import Counter, limits, witness


def exact(label, cap, total):
    return Counter(label, cap, total, total)


class Audit(unittest.TestCase):
    def test_parallel_cap(self):
        self.assertEqual(limits(4, 4, 2, [exact("a",1,4), exact("b",2,0)]),
                         (0, 0), "one source cannot serve two simultaneous units")
        self.assertEqual(limits(4, 4, 2, [exact("both",3,4)]), (0, 2))

    def test_equality(self):
        self.assertEqual(limits(1, 1, 19, [exact("a",20,19)]), (1, 1),
                         "exact threshold belongs to hits")
        self.assertEqual(limits(1, 1, 19, [exact("a",20,18)]), (0, 0))

    def test_missing(self):
        self.assertIsNone(limits(4, None, 1, [exact("a",1,4)]))
        self.assertIsNone(limits(4, 1, 1, []))
        self.assertIsNone(limits(4, 1, 1, None))
        with self.assertRaises(ValueError):
            witness(2, None, 1, [], upper=False)

    def test_empty_is_not_missing(self):
        self.assertEqual(limits(4, 0, 1, [exact("a",1,4)]), (0,0))

    def test_repeated_provider(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            limits(2, 1, 1, [exact("same",1,2), exact("same",1,1)])

    def test_invalid(self):
        for n,m,q,r in [(0,0,1,(1,0,0)),(1,2,1,(1,0,0)),(1,1,2,(1,0,0)),
                        (1,1,1,(1,-1,0)),(1,1,1,(1,1,2)),(1,1,1,(2,2,1)),
                        (1,1,1,(True,0,1)),(1,1,1,(1,0,0.5)),(1,1,0,(1,1,1))]:
            with self.subTest(row=r), self.assertRaises(ValueError):
                limits(n,m,q,[Counter("a",*r)])

    def test_unknown_order(self):
        inputs = [exact("a",1,2), exact("b",1,2)]
        self.assertEqual(limits(4, 4, 2, inputs), (0,2))
        self.assertEqual(limits(4, 3, 1, inputs), (1,3))
        self.assertEqual(limits(4, 4, 2, reversed(inputs)), (0,2))

    def test_refinement(self):
        both = [exact("a",1,2), exact("b",1,2)]
        self.assertEqual(limits(2, 2, 2, both), (2,2))
        self.assertEqual(limits(2, 2, 2, [exact("a",1,2), exact("b",1,0)]), (0,0))

    def test_large_integers(self):
        n = 10**18+1
        self.assertEqual(limits(n, n, 1, [exact("x",1,n-1)]), (n-1,n-1))

    def test_noisy_totals(self):
        self.assertEqual(limits(4, 3, 1, [Counter("A",1,2,3)]), (1,3))
        self.assertEqual(limits(4, 3, 1, [Counter("A",1,0,4)]), (0,3))


if __name__ == "__main__":
    unittest.main(verbosity=2)
