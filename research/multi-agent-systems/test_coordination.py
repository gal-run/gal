"""Read the checked spec's output from standard input. Never run a worker."""
import dataclasses
import itertools
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coordination import Snapshot, arrangement, select


def rows(stream):
    flag = {'true': True, 'false': False}
    for line in stream:
        if not line.startswith('case '):
            continue
        _, free, stop, fail, pause, width, busy, waiting, allowed, parallel, serial = line.split()
        snapshot = Snapshot(int(width), int(busy), int(waiting), flag[free], flag[stop], flag[fail], flag[pause])
        yield snapshot, flag[allowed], int(parallel), int(serial)


def check_claim(snapshot, result, expected):
    if result != expected:
        raise AssertionError(f'claim disagrees for {snapshot}')


class GeneralPolicy(unittest.TestCase):
    def test_checked_model(self):
        self.assertEqual(len(expected), 768)
        self.assertEqual(len({row[0] for row in expected}), 768)
        for state, yes, parallel, serial in expected:
            check_claim(state, state.permits_claim(), yes)
            if yes:
                claimed = dataclasses.replace(state, ready=False, running=state.running + 1)
                self.assertFalse(claimed.permits_claim())
                self.assertLessEqual(claimed.running, state.width)
            for single, places in ((True, serial), (False, parallel)):
                self.assertEqual(state.places(serial=single), places)
                if places:
                    self.assertLessEqual(places + state.running + state.pending, state.width)

    def test_budget_and_renaming(self):
        costs = (3, 1, 2)
        # First affordable ordered subset, with earlier tasks preferred lexicographically.
        for budget, places in itertools.product(range(7), range(5)):
            best = max(bits for bits in itertools.product((0, 1), repeat=3)
                       if sum(bits) <= places and sum(b * c for b, c in zip(bits, costs)) <= budget)
            for names in (('a', 'b', 'c'), ('beta', 'gamma', 'alpha')):
                actual, deferred, left = select(zip(names, costs), places, budget)
                self.assertEqual(actual, [n for n, chosen in zip(names, best) if chosen])
                self.assertEqual(set(deferred), set(names) - set(actual))
                self.assertEqual(left + sum(b * c for b, c in zip(best, costs)), budget)
                self.assertGreaterEqual(left, 0)

    def test_invalid_inputs(self):
        for candidates in ([('t', 1), ('t', 1)], [('t', 0)], [('', 1)], [('t', True)]):
            with self.assertRaises(ValueError):
                select(candidates, 2, 4)
        for data in ({'width': 0}, {'width': 1, 'running': -1}, {'width': 1, 'ready': 1}):
            with self.assertRaises(ValueError):
                Snapshot(**data)

    def test_arrangements(self):
        self.assertEqual(arrangement(2, 0, True, threshold=2), 'workflow')
        self.assertEqual(arrangement(2, 1, False, threshold=2), 'swarm')
        self.assertEqual(arrangement(2, 2, False, threshold=2), 'conversation')
        self.assertEqual(arrangement(1, 0, False, threshold=2), 'conversation')

    def test_wrong_boundary(self):
        state = Snapshot(width=2, pending=2)
        _, permitted, _, _ = next(row for row in expected if row[0] == state)
        broken = state.running < state.width and state.pending <= state.width
        self.assertTrue(broken)
        with self.assertRaisesRegex(AssertionError, 'claim disagrees'):
            check_claim(state, broken, permitted)


if __name__ == '__main__':
    expected = list(rows(sys.stdin))
    unittest.main()
