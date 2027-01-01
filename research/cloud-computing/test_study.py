"""Independent regression cases and a deliberate loss of locality."""
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study as s


class Claims(unittest.TestCase):
    def test_split(self):
        r = s.answers([("A", (2, 0)), ("B", (0, 2))], "AB", (2, 2))
        self.assertEqual(r, (True, True, False), "split capacity admitted")

    def test_boundary_and_eligibility(self):
        rows = [("A", (2, 2)), ("B", (0, 0))]
        self.assertEqual(s.answers(rows, "A", (2, 2)), (True, True, True))
        self.assertEqual(s.answers(rows, "B", (2, 2)), (True, False, False))
        self.assertEqual(s.answers(rows, "AB", (3, 2)), (False, False, False))

    def test_count_once(self):
        one = ("A", (1, 1))
        self.assertEqual(s.answers([one, one], "A", (2, 2)), (False, False, False))
        self.assertIsNone(s.answers([one, ("A", (2, 2))], "A", (2, 2)))
        self.assertIsNone(s.answers([one], "AB", (2, 2)))
        self.assertIsNone(s.answers([("A", None)], "A", (2, 2)))

    def test_two_claims(self):
        self.assertIsNone(s.debit(s.debit((2, 2), (2, 2)), (2, 2)))
        states = list(product(range(4), repeat=2))
        for a, x, y in product(states, repeat=3):
            left = s.debit(a, x)
            success = left is not None and s.debit(left, y) is not None
            self.assertEqual(success, x[0]+y[0] <= a[0] and x[1]+y[1] <= a[1])

    def test_stale_release(self):
        self.assertEqual(s.available(1, 1, True, False), 1)
        self.assertEqual(s.available(1, 1, True, True), 2)
        self.assertIsNone(s.available(1, 1, False, True))

    def test_refusal(self):
        for pair in ((-1, 2), (True, 2), (2,), (1, 2.0)):
            with self.assertRaises(ValueError):
                s.debit(pair, (2, 2))

    def test_independent_counts(self):
        # A single coordinate fails in (0,0), (0,1), (1,0).
        # A machine fits in 3 x 3 states, so 16 of its 25 states fail.
        _, results, _ = s.placements()
        self.assertEqual([r["cloud"] for r in results], [(25-3)**2]*3)
        self.assertEqual([r["pool"] for r in results], [9*25, 9*25, 22**2])
        self.assertEqual([r["one"] for r in results], [9*25, 9*25, 25**2 - 16**2])


class Completion(unittest.TestCase):
    def test_gaps(self):
        for gap, opt, fifo in ((0, 6, 7), (1, 8, 9)):
            r = s.batch([2, 2, 2, 3, 3], 2, gap)
            self.assertEqual((r["floor"], r["optimum"], r["fifo"]), (opt, opt, fifo))
            self.assertEqual(r["witness"], [0, 0, 0, 1, 1])

    def test_indivisible(self):
        r = s.batch([2, 2, 2], 2, 0)
        self.assertEqual((r["floor"], r["optimum"]), (3, 4))

    def test_idle_workers(self):
        self.assertEqual(s.batch([2], 3, 10)["optimum"], 2)
        for args in [([], 1, 0), ([1], 0, 1), ([1], 2, -1), ([1, 0], 1, 0)]:
            with self.assertRaises(ValueError):
                s.batch(*args)


if __name__ == "__main__":
    unittest.main(verbosity=2)
