"""Fast structural checks. Constructed payoffs here are never empirical results."""

import importlib.util
import itertools
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("evaluate", HERE / "evaluate.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
S = V.S


class Check(unittest.TestCase):
    def setUp(self):
        self.rows = [[-100, 80, 10 + i, 30] for i in range(S.WIDTH)]
        self.train = (self.rows, [1] * S.WIDTH)
        self.flip = ([[-x for x in a] for a in self.rows], [1] * S.WIDTH)

    def test_layout(self):
        self.assertEqual(set(S.E.M.SPLIT), {"train", "dev", "test"})
        with self.assertRaises(AssertionError):
            S.fit([dict(split="train"), dict(split="dev"), dict(split="test")])
        self.assertEqual(S.START, ((2,) * 8, "one"))
        self.assertEqual(S.SLOTS, 24)
        self.assertEqual(S.SEEDS, 32)

    def test_selection(self):
        visits = [dict(slot=k, train=t, dev=d) for k, (t, d) in enumerate([(100, 0), (3, 6), (4, 6), (4, 6)])]
        self.assertEqual(S.choose(visits)["slot"], 2)
        self.assertEqual(S.utility(dict(useful=0, violation=1, repair=1)), -105)
        self.assertEqual(S.utility(dict(useful=0, violation=0, repair=1)), -5)

    def test_trajectory(self):
        changes = 0
        for seed in range(S.SEEDS):
            start = None
            for name in S.SEARCHES:
                a = S.trajectory(self.train, self.train, name, seed)
                b = S.trajectory(self.train, self.flip, name, seed)
                self.assertEqual(len(a), S.SLOTS)
                self.assertEqual([i["table"] for i in a], [i["table"] for i in b])
                scores = [r["incumbent"] for r in a]
                self.assertEqual(scores, sorted(scores))
                if name == "fixed":
                    start = a[1]["table"]
                    self.assertEqual({i["op"] for i in a}, {"one"})
                if name == "recursive":
                    self.assertEqual(start, a[1]["table"])
                    changes += sum(r["before"] != r["after"] for r in a)
        self.assertGreater(changes, 0)

    def test_one_step(self):
        table = S.START[0]
        self.assertEqual(len(list(V.support(table, "two", self.train))), 252)
        self.assertEqual(len(list(V.support(table, "one", self.train))), 24)
        loss = list(V.support(table, "loss", self.train))
        self.assertEqual(len(loss), 3)
        self.assertTrue(all(t[0] != table[0] for t in loss))
        tie = ([self.rows[0]] * 8, [1] * 8)
        scores = V.one_step(tie, self.train)
        self.assertEqual(scores["one"]["exact"], scores["loss"]["exact"])
        for v in V.one_step(self.train, self.flip).values():
            self.assertLess(v["gain"], 0)

    def test_exhaustive_small_search(self):
        # Re-evaluate training utility directly and compare with the sufficient-statistic table.
        best = max(S.score(t, self.rows) for t in itertools.product(range(4), repeat=S.WIDTH))
        self.assertEqual(best, sum(max(row) for row in self.rows))
        for name in S.SEARCHES:
            path = S.trajectory(self.train, self.flip, name, 1)
            self.assertLessEqual(S.choose(path)["train"], best)

    def test_history(self):
        spec = importlib.util.spec_from_file_location("history", HERE / "history.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for seed in range(S.SEEDS):
            rows = S.trajectory(self.train, self.flip, "fixed", seed)
            state, history = module.reconstruct(rows)
            self.assertEqual(S.score(state, self.rows), rows[-1]["incumbent"])
            for i, edits in enumerate(history):
                for action, gain in edits.items():
                    self.assertEqual(gain, self.rows[i][action] - self.rows[i][S.WITNESS])
            altered_dev = [r | {"dev": -100000} for r in rows]
            self.assertEqual(module.reconstruct(altered_dev), (state, history))
            for start in (state, S.START[0]):
                blind = module.adapt(seed, start, self.rows, [{} for _ in history])
                guided = module.adapt(seed, start, self.rows, history)
                self.assertEqual(sorted(x["cell"] for x in guided["visits"]), list(range(S.WIDTH)))
                self.assertEqual(
                    [x["first"] for x in guided["visits"]], [x["action"] for x in blind["visits"]]
                )
                self.assertGreaterEqual(guided["dev"], S.score(start, self.rows))


if __name__ == "__main__":
    unittest.main(verbosity=2)
