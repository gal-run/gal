"""Adversarial examples for measurement bookkeeping, without executing a client."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reduce as R
import collect
import edges
L = R.L


class Readings(unittest.TestCase):
    def test_frame(self):
        self.assertEqual(len(set(L.cases())), 532)
        self.assertEqual(len(set(L.directions())), 121)
        for k in range(128):
            dirs, files = L.files(k)
            self.assertEqual(len(files), k.bit_count())
            self.assertEqual(dirs, ("", "src", "src/sample", "tests"))
            self.assertEqual(len(set(files.values())), len(files))

    def test_rule_orientation(self):
        words = list(L.directions())
        def evaluate(fn):
            return R.rules([dict(word=w, decision=fn(w), hits=1) for w in words])
        self.assertEqual(evaluate(lambda w: w[0])["weaker"], 0)
        self.assertGreater(evaluate(lambda w: w[-1])["weaker"], 0)
        self.assertEqual(evaluate(lambda w: min(w))["first"], 59)
        self.assertEqual(evaluate(lambda w: "-")["decided"], 0)

    def change(self, mutate, repack=False):
        records = [json.loads(x) for x in R.PRIMARY.read_text().splitlines()]
        mutate(records)
        if repack:
            records[0]["receipt"] = R.checksum(records[0]["rows"])
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp)/"test.jsonl"
            file.write_text("".join(L.canonical(x)+"\n" for x in records))
            return R.load(file)

    def test_modified_reading(self):
        with self.assertRaises(AssertionError):
            self.change(lambda v: v[0]["rows"][4].update(tags=""))
        mutated = self.change(lambda v: v[0]["rows"][4].update(tags=""), True)
        self.assertEqual(R.results(mutated)["repeats"]["codex"]["differences"], [4])

    def test_forged_tag_and_repeated_coordinates(self):
        with self.assertRaises(AssertionError):
            self.change(lambda v: v[0]["rows"][4].update(tags="3"), True)
        with self.assertRaises(AssertionError):
            self.change(lambda v: v[0]["rows"][3].update(cwd=2), True)
        with self.assertRaises(AssertionError):
            self.change(lambda v: v.pop())

    def test_boundary_readings(self):
        forward, back = json.loads((R.DATA/"boundaries-20261215.json").read_text())
        self.assertEqual(forward, back[::-1])
        self.assertEqual([r["name"] for r in forward], [x[0] for x in edges.cases()])
        self.assertEqual([r["tags"] for r in forward], ["", "", "", "1", "04", "0", "0", "0"])
        self.assertEqual([r["warnings"] for r in forward[4:]], [
            ["partial:1768", "combined:32770"], ["partial:1"], ["skipped"], ["partial:32768", "skipped"]])

    def test_empty_lab_and_invalid_worker_limit(self):
        self.assertEqual(len(collect.BINARY), 2)
        with self.assertRaises(ValueError):
            collect.command("/empty", "codex", 0, None, None)
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(FileNotFoundError):
                collect.command(folder, "pi", 1, None, None)


if __name__ == "__main__":
    assert __debug__
    unittest.main()
