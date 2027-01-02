"""Compare the queue to the formal model and exercise the single human-facing batch."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import threading
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
from team import Policy, Question, Queue, decisions, disposition


def bit(s):
    return {'true': True, 'false': False}[s]


def answer(key, refused=False):
    return dict(scope='edition', id=key, refused=refused, answer=None if refused else 'B')


class TeamTests(unittest.TestCase):
    def test_formal_cases(self):
        sizes = replies = 0
        for line in checked:
            tag, *args = line.split()
            if tag == 'slots':
                w, k, b, q = map(int, args[:4])
                policy = Policy(w, k, bit(args[4]), bit(args[5]))
                actual = policy.places(b, q, bit(args[6]))
                self.assertEqual(actual, int(args[7]), 'capacity mismatch ' + line.strip())
                sizes += 1
            if tag == 'release':
                scope, facts, lead, refused, expected = map(bit, args)
                original = Question('Style?', 'edition 1', 'A')
                current = original if facts else Question('Style?', 'edition 2', 'A')
                receipt = answer(original.identity('edition', 'a', True), refused)
                state = disposition('edition' if scope else 'different', current.identity('edition', 'a', True),
                                    receipt, from_lead=lead)
                self.assertEqual(state == 'ready', expected)
                if scope and facts and lead and refused:
                    self.assertEqual(state, 'refused')
                replies += 1
        self.assertEqual((sizes, replies), (1152, 16))

    def test_last_claim(self):
        queue = Queue('edition', Policy(4, 4))
        queue.register(['final'])
        gate = threading.Barrier(12)
        with ThreadPoolExecutor(max_workers=12) as pool:
            claims = list(pool.map(lambda i: (gate.wait(), queue.take(str(i)))[1], range(12)))
        self.assertEqual(claims.count('final'), 1)
        with self.assertRaises(ValueError):
            queue.finish('other', 'final')
        owner = str(claims.index('final'))
        self.assertIsNone(queue.take(owner))
        queue.finish(owner, 'final')
        self.assertIsNone(queue.take('other'))

    def test_distinct_resources(self):
        queue = Queue('edition', Policy(workers=1, questions=2))
        queue.register(['first', 'second', 'dates', 'third', 'deferred'])
        for task, candidate in [('first', 'A'), ('second', 'B')]:
            self.assertEqual(queue.take('worker'), task)
            queue.finish('worker', task, question=Question('Style?', 'same', candidate, ('A', 'B')))
        self.assertEqual(queue.take('worker'), 'dates')
        queue.finish('worker', 'dates')
        self.assertEqual(queue.take('worker'), 'third')
        queue.finish('worker', 'third', question=Question('Style?', 'changed', 'A', ('A', 'B')))
        self.assertIsNone(queue.take('worker'))
        groups = queue.inspect()['questions']
        self.assertEqual(len(groups), 2)
        first = next(q for q in groups if 'first' in q['owners'])
        self.assertEqual(first['owners'], {'first': 'A', 'second': 'B'})
        reply = answer(first['id'])
        self.assertEqual(decisions('edition', groups, [reply], from_lead=True),
                         {'first': 'ready', 'second': 'ready', 'third': 'waiting'})
        self.assertEqual(decisions('edition', groups, [answer(first['id'], True)], from_lead=True)['first'], 'refused')
        for updates, lead in [([reply], False), ([reply, reply], True), ([dict(reply, scope='old')], True),
                              ([dict(reply, answer='')], True), ([dict(reply, answer='Z')], True)]:
            with self.assertRaises(ValueError):
                decisions('edition', groups, updates, from_lead=lead)
        groups[0]['owners'].clear()
        self.assertTrue(queue.inspect()['questions'][0]['owners'])

    def test_options_and_grouping(self):
        for group, choices, count in [(True, ('A', 'B'), 1), (True, ('B', 'A'), 2), (False, ('A', 'B'), 2)]:
            q = Queue('edition', Policy(group=group))
            q.register(['a', 'b'])
            for options in [('A', 'B'), choices]:
                q.finish('one', q.take('one'), question=Question('Style?', 'facts', 'A', options))
            self.assertEqual(len(q.inspect()['questions']), count)

    def test_pause_failure_cancellation(self):
        for pause, review in [(False, True), (True, False)]:
            q = Queue('edition', Policy(pause=pause, review=review))
            q.register(['a', 'b'])
            q.take('one')
            self.assertIsNone(q.take('two'))
            q.finish('one', 'a', question=Question('Style?', 'facts', 'A'))
            self.assertIsNone(q.take('two'))
        for fail in [False, True]:
            cancelled = threading.Event()
            q = Queue('edition', Policy(), cancelled=cancelled.is_set)
            q.register(['a', 'b'])
            q.take('one')
            if not fail:
                cancelled.set()
            q.finish('one', 'a', failed=fail)
            self.assertIsNone(q.take('two'))
            self.assertEqual(q.inspect()['tasks']['a'], 'failed' if fail else 'cancelled')


if __name__ == '__main__':
    checked = list(sys.stdin)
    unittest.main()
