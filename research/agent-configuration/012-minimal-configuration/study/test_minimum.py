"""Tests for minima, witnesses, edit bounds and observer assumptions."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import minimum as M
import verify as V


class Minimal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = M.E.measured()
        cls.rows = {(r["group"], r["source"]): r for r in map(json.loads, M.ROWS.read_text().splitlines())}

    def test_empty(self):
        for group in M.GROUPS:
            row = self.rows[group, 0]
            self.assertEqual(set(row["optima"]), set(M.KINDS))
            self.assertTrue(all(v == [0] for v in row["optima"].values()))
            self.assertEqual(row["unsafe"], {})

    def test_one_layout(self):
        pi = self.rows[2, 127]["optima"]
        self.assertEqual((pi["today"], pi["one"], pi["two"], pi["any"]), ([42], [59], [127], [127]))
        self.assertEqual(self.rows[1, 3]["unsafe"]["one"]["case"], [2, 2, "codex", 0, "0", ""])
        self.assertEqual(self.rows[63, 127]["optima"]["today"], [127])

    def test_scope(self):
        leaf = self.rows[16, 8]
        self.assertEqual(leaf["optima"]["leaf"], [0])
        self.assertEqual(leaf["unsafe"]["leaf"]["case"], [0, 0, "openhands", 1, "3", ""])

    def test_allow_ties(self):
        self.assertEqual(M.best([(0, 1), (1, 2), (2, 3), (3, 3)], 2), [1, 2])
        self.assertEqual(M.best([(0, 1), (1, 2), (2, 3), (3, 3)], 3), [2])
        with self.assertRaises(AssertionError):
            M.best([], 1)

    def test_edits(self):
        self.assertEqual(M.edits(3, "one"), [0, 1, 2])
        self.assertEqual(M.edits(3, "two"), [0, 1, 2, 3])
        self.assertEqual(M.edits(126, "addition"), [0, 1])
        self.assertEqual(M.apply(2, "one", 1), 2)
        self.assertEqual(M.apply(2, "addition", 1), 3)

    def test_reject_hidden_switch_and_invented_output(self):
        # A reader may consult a file but hide its identity. Such a switch
        # invalidates the general deletion theorem's stability hypothesis.
        hidden = [("0" if i & 1 and not i & 2 else "",) for i in M.MASKS]
        self.assertEqual(V.seen(hidden[3]), 0)
        self.assertNotEqual(hidden[3], hidden[1])
        with self.assertRaises(AssertionError):
            V.law(hidden)
        with self.assertRaises(AssertionError):
            V.law([("0",)]*128)

    def test_addition_can_fail_for_a_different_selector(self):
        # Both identities appear together or neither appears. Removing an
        # unobserved switch can change the result of adding the other file.
        joined = [("01" if i & 3 == 3 else "",) for i in M.MASKS]
        self.assertEqual(joined[0], joined[1])
        self.assertNotEqual(joined[0 | 2], joined[1 | 2])
        with self.assertRaises(AssertionError):
            V.law(joined)


if __name__ == "__main__":
    assert __debug__
    unittest.main()
