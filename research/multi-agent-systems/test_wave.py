"""Exercise the allocator with the cases printed by formal/Wave.lean."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coordination import IncompatibleWave, propose


def refuse(_):
    raise IncompatibleWave('requires a later stage')


class Wave(unittest.TestCase):
    def test_checked_results(self):
        total = 0
        for line in sys.stdin:
            if not line.startswith('wave '):
                continue
            ok, tasks, places, price, budget, count, balance = map(int, line.split()[1:])
            candidates = [(str(i), price) for i in range(tasks)]
            offer, deferred, left, problem = propose(iter(candidates), places, budget,
                                                    build=tuple if ok else refuse)
            self.assertEqual(left, balance, 'balance differs from the checked model')
            self.assertEqual(offer, tuple(str(i) for i in range(count)) or None)
            self.assertEqual(set(deferred), {str(i) for i in range(count, tasks)})
            self.assertEqual(problem is not None, bool(not ok and tasks and places and price <= budget))
            total += 1
        self.assertEqual(total, 2592)

    def test_restore_reasons_after_a_refusal(self):
        costs = [('first', 3), ('next', 1), ('large', 4)]
        def run(allowed):
            return propose(costs, 2, 3, build=tuple if allowed else refuse)
        with ThreadPoolExecutor(4) as workers:
            results = list(workers.map(run, [False, True] * 16))
        for blocked, admitted in zip(results[::2], results[1::2]):
            self.assertEqual(blocked, (None, {'first': 'arrangement', 'next': 'arrangement',
                                            'large': 'budget'}, 3, 'requires a later stage'))
            self.assertEqual(admitted, (('first',), {'next': 'budget', 'large': 'budget'}, 0, None))

    def test_invalid_builder_and_empty_offer(self):
        self.assertEqual(propose([('a', 2)], 0, 3, build=self.fail), (None, {'a': 'deferred'}, 3, None))
        with self.assertRaisesRegex(ValueError, 'needs a proposal'):
            propose([('a', 1)], 1, 1, build=lambda _: None)
        with self.assertRaisesRegex(ValueError, 'malformed'):
            propose([('a', 1)], 1, 1, build=lambda _: int('malformed'))


if __name__ == '__main__':
    unittest.main()
