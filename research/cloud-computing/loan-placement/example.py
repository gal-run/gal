"""Compose the two cloud studies on synthetic, disjoint physical sources."""
from itertools import product
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/"002-when-can-a-cloud-lend")]
from study import debit
from experiment import budget


def count(cpu, memory, cost):
    """Each tuple is (capacity, peak, demand, growth, return horizon)."""
    if len(cost) != 2 or any(type(q) is not int or q <= 0 for q in cost):
        raise ValueError("both costs must be positive integers")
    free = (budget(*cpu), budget(*memory))
    if None in free:
        return None
    jobs = 0
    while (left := debit(free, cost)) is not None:
        free = left
        jobs += 1
    return jobs


def example(i, j, allowed):
    if allowed not in ("A", "B", "AB"):
        raise ValueError("unknown eligibility")
    light = (8, 6, 2, 1, 1)
    a = count(light, (8, 6, 4, 1, i), (2, 3)) if "A" in allowed else 0
    b = count((8, 6, 4, 1, j), light, (3, 2)) if "B" in allowed else 0
    if a is None or b is None:
        return None
    return a, b, a+b


def render(log):
    rows = []
    for i, j, allowed in product((1, 2), (1, 2), ("A", "B", "AB")):
        rows.append(",".join(map(str, (i, j, allowed, *example(i, j, allowed)))))
    expected = [s[5:] for s in log.splitlines() if s.startswith("case ")]
    if rows != expected:
        raise ValueError("sequential debits differ from proved maximum")
    return "memory_horizon_A,cpu_horizon_B,eligible,jobs_A,jobs_B,maximum\n" + "\n".join(rows) + "\n"


class Tests(unittest.TestCase):
    def test_colocation(self):
        self.assertEqual(example(2, 2, "AB"), (0, 0, 0), "unsafe memory loan")
        self.assertEqual(example(1, 2, "AB"), (1, 0, 1))
        self.assertEqual(example(2, 1, "AB"), (0, 1, 1))
        self.assertEqual(example(1, 1, "AB"), (1, 1, 2))

    def test_eligibility(self):
        self.assertEqual(example(1, 2, "B"), (0, 0, 0))
        self.assertEqual(example(2, 1, "A"), (0, 0, 0))
        with self.assertRaises(ValueError):
            example(1, 2, "unknown")

    def test_unknown(self):
        self.assertIsNone(example(None, 1, "AB"))
        self.assertEqual(example(None, 1, "B"), (0, 1, 1))
        with self.assertRaises(ValueError):
            count((2, 2, 1, 1, 2), (3, 3, 1, 1, 2), (0, 1))

    def test_multiple(self):
        self.assertEqual(count((12, 5, 1, 2, 1), (16, 8, 2, 1, 2), (2, 3)), 4)
        self.assertEqual(count((8, 8, 1, 0, 2), (16, 8, 2, 1, 2), (2, 3)), 3)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--table":
        sys.stdout.write(render(Path(sys.argv[2]).read_text()))
    else:
        unittest.main(verbosity=2)
