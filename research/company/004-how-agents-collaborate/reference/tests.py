#!/usr/bin/env python3
"""Tests for reference/forge.py: each theorem of formal/Forge.lean as an assertion, and a mutation of each rule that must fail one.

  python3 -IB reference/tests.py          (from research/company/004-how-agents-collaborate)

The first part runs the assertions on the implementation. The second replaces one rule at a time with a broken one and requires
at least one test to fail, so a rule nobody tests would be found here.
"""
import itertools
import os
import random
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forge  # noqa: E402

H = lambda n: ("human", n)  # noqa: E731
A = lambda n: ("agent", n)  # noqa: E731
MT = {1: [H(10), H(11)], 2: [H(12)], 3: [A(13)]}


def random_archive(rng, steps=40):
    archive, posted = [], 0
    for _ in range(steps):
        mid = rng.randint(1, 25)
        parent = rng.choice([None, rng.randint(1, 25)])
        out = forge.post(archive, (mid, parent, H(rng.randint(0, 3))))
        posted += out is not None
        archive = out if out is not None else archive
    return archive, posted


class Archive(unittest.TestCase):                                # (a)
    def test_posting_keeps_every_message_and_the_archive_good(self):
        rng = random.Random(4)
        for _ in range(200):
            archive, _ = random_archive(rng)
            self.assertTrue(forge.good(archive))
            for mid, parent, author in [(rng.randint(1, 30), rng.choice([None, rng.randint(1, 30)]), H(0)) for _ in range(8)]:
                out = forge.post(archive, (mid, parent, author))
                if out is not None:
                    self.assertTrue(all(m in out for m in archive))
                    self.assertTrue(forge.good(out))

    def test_a_taken_identifier_is_refused(self):
        self.assertIsNone(forge.post([(5, None, H(1))], (5, None, H(2))))

    def test_a_reply_must_be_to_an_older_archived_message(self):
        archive = [(5, None, H(1))]
        self.assertIsNone(forge.post(archive, (7, 6, H(2))))          # parent not archived
        self.assertIsNone(forge.post(archive, (4, 5, H(2))))          # parent not older
        self.assertIsNone(forge.post(archive, (5, 5, H(2))))          # a reply to itself
        self.assertIsNotNone(forge.post(archive, (6, 5, H(2))))


class Series(unittest.TestCase):                                 # (b), (e)
    def record(self, reviews, accepts):
        return {"reviews": reviews, "accepts": accepts}

    def test_a_series_needs_a_review_by_someone_other_than_its_author(self):
        s = (1, H(20), [1])
        self.assertIsNone(forge.apply_series(MT, self.record([(1, H(20))], [(1, 1, H(10))]), [], s))   # the author's own review
        self.assertIsNone(forge.apply_series(MT, self.record([(2, H(21))], [(1, 1, H(10))]), [], s))   # a review of another series
        self.assertIsNotNone(forge.apply_series(MT, self.record([(1, H(21))], [(1, 1, H(10))]), [], s))

    def test_every_area_the_series_touches_needs_an_accepting_maintainer(self):
        s = (1, H(20), [1, 2])
        rec = self.record([(1, H(21))], [(1, 1, H(10))])
        self.assertIsNone(forge.apply_series(MT, rec, [], s))                                          # area 2 has none
        rec = self.record([(1, H(21))], [(1, 1, H(10)), (1, 2, H(12))])
        self.assertIsNotNone(forge.apply_series(MT, rec, [], s))
        rec = self.record([(1, H(21))], [(1, 1, H(12)), (1, 2, H(12))])                                  # H12 does not maintain area 1
        self.assertIsNone(forge.apply_series(MT, rec, [], s))

    def test_an_acceptance_in_one_area_is_not_an_acceptance_in_another(self):
        s = (1, H(20), [1, 2])
        rec = self.record([(1, H(21))], [(1, 1, H(10)), (1, 1, H(12))])    # H12 accepted area 1, which H12 does not maintain
        self.assertIsNone(forge.apply_series(MT, rec, [], s))

    def test_a_series_that_touches_no_area_is_refused(self):
        self.assertIsNone(forge.apply_series(MT, self.record([(1, H(21))], []), [], (1, H(20), [])))

    def test_the_entry_is_under_a_maintainer_and_the_tree_is_kept(self):
        s = (1, H(20), [1, 2])
        rec = self.record([(1, H(21))], [(1, 1, H(11)), (1, 2, H(12))])
        tree = [(9, H(30), H(10))]
        out = forge.apply_series(MT, rec, tree, s)
        self.assertEqual(out[0], (1, H(20), H(11)))
        self.assertIn(out[0][2], MT[1])
        self.assertEqual(out[1:], tree)

    def test_a_tree_built_by_applying_and_merging_stays_responsible(self):
        rng = random.Random(8)
        for _ in range(100):
            tree = []
            for sid in range(1, 6):
                areas = rng.sample([1, 2], rng.randint(0, 2))
                rec = self.record([(sid, H(rng.randint(20, 22)))], [(sid, a, rng.choice(MT[a])) for a in areas])
                out = forge.apply_series(MT, rec, tree, (sid, H(20), areas))
                tree = out if out is not None else tree
            sub = tree
            merged = forge.merge_into(True, [], sub)
            self.assertTrue(forge.responsible(MT, tree) and forge.responsible(MT, merged))


class Signoff(unittest.TestCase):                                # (c)
    def test_an_agent_never_signs(self):
        for n in range(10):
            self.assertFalse(forge.registered_human(range(10), A(n)))

    def test_only_registered_humans_pass(self):
        self.assertTrue(forge.signoffs_ok([1, 2], [H(1), H(2)]))
        self.assertFalse(forge.signoffs_ok([1, 2], [H(1), H(3)]))
        self.assertFalse(forge.signoffs_ok([1, 2], [H(1), A(1)]))
        self.assertTrue(forge.signoffs_ok([1], []))


class Window(unittest.TestCase):                                 # (d)
    def test_no_merge_while_the_window_is_closed(self):
        self.assertIsNone(forge.merge_into(False, [(1, H(1), H(10))], [(2, H(1), H(10))]))

    def test_an_open_window_keeps_the_integration_tree(self):
        integration = [(1, H(1), H(10))]
        out = forge.merge_into(True, integration, [(2, H(1), H(10))])
        self.assertTrue(all(e in out for e in integration))


# ---- the mutations: one broken rule at a time ----
def post_without_id_check(archive, msg):
    mid, parent, _ = msg
    if parent is None or (parent in forge.ids(archive) and parent < mid):
        return [msg] + list(archive)
    return None


def post_any_parent(archive, msg):
    mid, parent, _ = msg
    return None if mid in forge.ids(archive) else [msg] + list(archive)


def reviewed_by_anyone(record, series):
    return any(s == series[0] for s, _ in record["reviews"])


def accepted_in_any_area(maintainers, record, series, area):
    for m in maintainers.get(area, []):
        if any(s == series[0] and who == m for s, _a, who in record["accepts"]):
            return m
    return None


def agents_may_sign(registered, party):
    return party[1] in registered


def merge_ignores_the_window(window_open, integration, subtree):
    return list(subtree) + list(integration)


def apply_under_the_author(maintainers, record, tree, series):
    out = forge.__dict__["_original_apply"](maintainers, record, tree, series)
    return None if out is None else [(out[0][0], out[0][1], out[0][1])] + out[1:]


MUTATIONS = [
    ("an archive that accepts a taken identifier", "post", post_without_id_check),
    ("an archive that accepts a reply to a missing or younger message", "post", post_any_parent),
    ("a review by the author counts", "reviewed_by_other", reviewed_by_anyone),
    ("an acceptance in one area counts for another", "accepted_in_area", accepted_in_any_area),
    ("an agent's sign-off is accepted", "registered_human", agents_may_sign),
    ("a merge while the window is closed", "merge_into", merge_ignores_the_window),
    ("an entry made under the series' author", "apply_series", apply_under_the_author),
]


def run_suite():
    suite = unittest.TestSuite()
    loader = unittest.defaultTestLoader
    for case in (Archive, Series, Signoff, Window):
        suite.addTests(loader.loadTestsFromTestCase(case))
    result = unittest.TestResult()
    suite.run(result)
    return result


if __name__ == "__main__":
    forge._original_apply = forge.apply_series
    base = run_suite()
    print(f"tests: {base.testsRun} run, {len(base.failures)} failures, {len(base.errors)} errors")
    ok = base.wasSuccessful()
    for label, name, mutant in MUTATIONS:
        with mock.patch.object(forge, name, mutant):
            r = run_suite()
        caught = len(r.failures) + len(r.errors)
        print(f"mutation {'caught' if caught else 'MISSED'} ({caught} tests failed): {label}")
        ok = ok and caught > 0
    sys.exit(0 if ok else 1)
