"""Negative controls for the schedule, receipt validators, estimands and project resampling."""
from collections import Counter, defaultdict
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze as A
import recount as Q
R, D, P = A.R, A.D, A.P
ROOT = D.DATA


class Protocol(unittest.TestCase):
    def test_envelopes(self):
        for raw in ('{"steps":[],"steps":[]}', '{"delta":[],"steps":[]}', '[[]]', '{}',
                    '{"unknown":[]}', '{"steps":null}', '{"steps":42}', '{"delta":{}}',
                    '```json\n{"steps":[]}\n```', '[]', ' '*20000+'{"steps":[]}',
                    '{"steps":[NaN]}', '{"steps":[Infinity]}', '[[['*800, None):
            self.assertEqual(D.unwrap(raw), (None, "!"))
        self.assertEqual(D.unwrap(' {"delta":[ [1, 2] ]} '), ("delta", "[[1,2]]"))
        self.assertEqual(D.unwrap('{"steps":[]}'), ("steps", "[]"))

    def test_balanced_allocations(self):
        m, schedule = R.design()
        self.assertEqual(len(schedule), 824)
        by_repo = defaultdict(Counter)
        for spec in m["rows"]:
            by_repo[spec["repo"]][spec["target"]] += 1
            self.assertEqual(set(spec["order"]), set(D.MAIN if len(spec["order"]) == 7 else D.ARMS))
            self.assertEqual(spec["files"]["rule"], spec["files"]["replica"])
            self.assertEqual(len(set(spec["order"])), len(spec["order"]))
        self.assertEqual(len(by_repo), 9)
        self.assertTrue(all(abs(t["delta"]-t["steps"]) <= 1 for t in by_repo.values()))
        self.assertEqual(Counter(a for s, a in schedule.values()),
                         {a: 92 if a in D.MAIN else 36 for a in D.ARMS})

    def test_layout_and_delivery(self):
        leaf = Path("src/mod")
        with self.assertRaises(AssertionError):
            D.locations(Path("../mod"), "rule", "steps")
        for key in D.KEYS:
            note = D.locations(leaf, "note", key)
            enabled = D.locations(leaf, "enabled", key)
            self.assertEqual(note[0], enabled[0])
            self.assertEqual((note[1], enabled[1]), ([], [D.NOTE]))
            nested = D.locations(leaf, "nested", key)[0]
            reverse = D.locations(leaf, "reverse", key)[0]
            self.assertEqual(list(nested.values()), list(reversed(reverse.values())))
            self.assertIn(key, nested["src/mod/AGENTS.md"])
            self.assertNotIn(key, nested["AGENTS.md"])
        self.assertEqual(R.visibility(), 48)


class Receipts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, schedule = R.design()
        cls.t = next(x for part in R.TABLES for x in R.read(ROOT/part.name) if x["test"]["admitted"])
        cls.s, cls.a = schedule[cls.t["index"]]
        cls.c = next(x for x in R.read(ROOT/R.CONTROLS.name) if x["task"] == cls.s["task"])

    def test_binding(self):
        R.validate_trial(self.t, self.s, self.a, self.t["index"])
        for path, value in (("tool_events", 1), ("unchanged", False), ("index", -1),
                            ("seconds", float("inf")), ("response_digest", "short"),
                            ("usage.cached_input_tokens", 10**12), ("usage.output_tokens", -1),
                            ("candidate.count", 25), ("candidate.removed", 421),
                            ("candidate.code", "empty"), ("prompt", ""), ("layout", ""),
                            ("test.checks", None), ("test.binding", ""), ("test.feature", -1),
                            ("test.outcomes", []), ("test.state", "fail"), ("repeat.exit", 1),
                            ("test.admitted", False), ("test.extra", True)):
            with self.subTest(path=path), self.assertRaises(AssertionError):
                row = deepcopy(self.t)
                target = row
                *parts, key = path.split(".")
                for part in parts:
                    target = target[part]
                target[key] = value
                R.validate_trial(row, self.s, self.a, self.t["index"])

    def test_controls(self):
        self.assertTrue(R.qualify(self.c["qualified"], self.s))
        for mode, index, value in (("base", 0, "passed"), ("base", -1, "missing"),
                                   ("gold", 0, "skipped"), ("gold", -1, "error")):
            check = deepcopy(self.c["qualified"])
            check[mode]["outcomes"][index] = value
            self.assertFalse(R.qualify(check, self.s))
        check = deepcopy(self.c["qualified"])
        check["gold"]["complete"] = False
        self.assertFalse(R.qualify(check, self.s))

    def test_pass_is_separate_from_key(self):
        row = deepcopy(self.t)
        row["convention"] = next(key for key in D.KEYS if key != self.s["target"])
        self.assertEqual(A.fields(row, self.s)["reason"], "wrong_key_only")
        self.assertEqual(Q.endpoints(row, self.s), dict(current=0, passed=1, delivered=0))
        row["convention"] = self.s["target"]
        self.assertTrue(A.fields(row, self.s)["delivered"])
        row["candidate"] = dict(code="empty", binding=None, added=0, removed=0, count=0, files=0)
        for stage in ["test", "repeat"]:
            row[stage].pop("exit")
            row[stage].update(outcomes=[], binding=None, state="invalid", seconds=0, admitted=False)
        R.validate_trial(row, self.s, self.a, row["index"])
        self.assertEqual(A.fields(row, self.s)["reason"], "empty")
        self.assertEqual(Q.endpoints(row, self.s), dict(current=1, passed=0, delivered=0))

    def test_combined_failure(self):
        for case, reason in ((0, "feature"), (-1, "regression"), (None, "both")):
            row = deepcopy(self.t)
            t = row["test"]
            t.update(state="fail", exit=1, admitted=False)
            for idx in ([0, -1] if case is None else [case]):
                t["outcomes"][idx] = "failed"
            R.validate_trial(row, self.s, self.a, row["index"])
            self.assertEqual(A.fields(row, self.s)["reason"], reason)
            self.assertFalse(A.fields(row, self.s)["delivered"])
            self.assertFalse(A.comparable(t, row["repeat"]))


class Stopping(unittest.TestCase):
    def test_empty_whole_and_cut_issue(self):
        positions = [({"task": "a"}, "x"), ({"task":"a"}, "y"), ({"task":"b"}, "w")]
        self.assertEqual(R.S.orders(positions, 0), {"a":[], "b":[]})
        self.assertEqual(R.S.orders(positions, 1), {"a":["x"], "b":[]})
        self.assertEqual(R.S.orders(positions, 2), {"a":["x","y"], "b":[]})
        self.assertEqual(R.S.orders(positions, 3), {"a":["x","y"], "b":["w"]})
        for invalid in (-1, 4):
            with self.assertRaises(AssertionError):
                R.S.orders(positions, invalid)

    def test_stop_and_trial_tampering(self):
        trials = [t for path in R.TABLES for t in R.read(ROOT/path.name)]
        record = D.load(R.S.PATH)
        manifest, _ = R.design()
        check = lambda t: R.S.check(manifest, record, t)
        self.assertEqual(sum(map(len,check(trials).values())), 754)
        for bad in (trials[1:], trials[:-1], [*trials, trials[0]],
                    trials[:-2]+[trials[-1],trials[-2]],
                    [trials[0]|{"response_digest":"0"*64},*trials[1:]]):
            with self.assertRaises(AssertionError):
                check(bad)
        for field, val in (("status","ok"),("index",755),("arm","blank"),("usage",{"input_tokens":1}),
                           ("unchanged",False),("tool_events",1)):
            changed = deepcopy(record)
            changed["recovery"][field] = val
            with self.assertRaises(AssertionError):
                R.S.check(manifest,changed,trials)

    def test_completion_limits(self):
        from bounds import limits
        table = [("a", 1, 0), ("a", 0, None), ("b", None, None)]
        r = limits(table)
        self.assertEqual([r["planned"],r["complete"]],[3,1])
        self.assertEqual(r["possible_net"],[-1,2])
        self.assertEqual(r["equal_project"],[-.5,.75])
        self.assertEqual(limits([("a",1,None)])["possible_net"],[0,1])
        self.assertEqual(limits([("a",None,1)])["possible_net"],[-1,0])
        self.assertEqual(limits([("a",1,0),("b",0,1)])["issue"],[0.,0.])
        self.assertEqual(limits([("a",None,None)])["issue"],[-1.,1.])
        with self.assertRaises(AssertionError):
            limits([("a",2,0)])


class Resampling(unittest.TestCase):
    def test_multiplicities(self):
        for n in range(1, 5):
            ordered = Counter(tuple(s.count(i) for i in range(n)) for s in product(range(n), repeat=n))
            self.assertEqual(ordered, dict(P.draws(n)))
        self.assertEqual(P.quantiles(Counter({-1: 1, 0: 38, 1: 1})), [-1, 0])
        self.assertEqual(P.quantiles(Counter({0: 1})), [0, 0])

    def test_exact_convolution(self):
        for sizes in [(1,), (2, 1), (3, 1, 2), (1, 1, 1, 1)]:
            for effects in product(*[range(-n, n+1) for n in sizes]):
                left = P.sensitivity(sizes, effects)
                right = Q.uncertainty(tuple(zip(effects, sizes, strict=True)))
                self.assertEqual({key: left[key] for key in right}, right)

    def test_unequal_weights(self):
        self.assertEqual(P.compare([]), {"n": 0})
        one = P.compare([("p", False, False)])["groups"]["p"]
        self.assertIsNone(one["omit_equal"])
        self.assertIsNone(one["omit_issue"])
        c = P.compare([("p", True, False), ("p", True, True), ("q", False, True)])
        self.assertEqual((c["wins"], c["ties"], c["losses"]), (1, 1, 1))
        self.assertEqual(c["delta"], 0)
        self.assertEqual(c["sensitivity"]["equal"]["delta"], -.25)
        self.assertEqual(c["sensitivity"]["issue"]["extreme"], 4)
        self.assertEqual(c["groups"]["p"]["omit_issue"], -1)
        self.assertEqual(c["groups"]["q"]["omit_equal"], .5)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--root":
        ROOT = Path(sys.argv[2]).resolve()
        del sys.argv[1:]
    assert __debug__
    unittest.main()
