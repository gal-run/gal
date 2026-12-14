"""Regression tests for the E006 placement checker."""
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_rules as placement


class Placement(unittest.TestCase):
    doc = {"rules": [dict(id="reply", text="Avoid marker", object="reply", settles="handover",
                          check=dict(kind="absent", paths="-", pattern="MARK"))]}

    def test_capped_agent_cannot_gate_reply_even_with_merge(self):
        points = placement.agents()["V1"] | {"host"}
        self.assertTrue(placement.errors(self.doc, points, "protected"))
        self.assertFalse(placement.errors(self.doc, points | {"end"}, "protected"))

    def test_settings_must_be_protected(self):
        for status in ("reachable", None):
            self.assertTrue(placement.errors(self.doc, {"end"}, status))

    def test_malformed_rule(self):
        for patch in (dict(id=""), dict(check={}), dict(check={"kind": "command", "argv": "true"}),
                      dict(check={"kind": "absent", "paths": "-", "pattern": "["})):
            doc = {"rules": [self.doc["rules"][0] | patch]}
            self.assertTrue(placement.errors(doc, {"end"}, "protected"))

    def test_reproduce(self):
        rows = list(placement.corpus())
        self.assertEqual(Counter(g for g, _ in rows), {0: 104, 1: 65, 2: 48, 3: 19})
        agents = placement.agents()
        self.assertEqual(len(agents), 27)
        for last, expected in [(0, 10), (1, 9)]:
            full = sum(all(placement.enforce.place(r, points | {"host"}) for g, r in rows if g <= last)
                       for points in agents.values())
            self.assertEqual(full, expected)


if __name__ == "__main__":
    unittest.main()
