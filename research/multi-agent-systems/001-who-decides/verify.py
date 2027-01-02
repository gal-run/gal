"""Compare the executable model with the proof examples and reject broken traces."""
import csv
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
import study


class CapacityTests(unittest.TestCase):
    def test_all_rows_and_lean_examples(self):
        rows = list(study.rows())
        self.assertEqual(len(rows), 11 * 10 * 4 * 5)
        self.assertEqual(len({tuple(row[:4]) for row in rows}), len(rows))
        examples = [row[2:3] + row[4:7] for row in rows if row[:2] == [5, 5] and row[3] == 4]
        self.assertEqual(examples, json.loads(Path(sys.argv[1]).read_text().splitlines()[-1]))
        with Path("data/2027-01-01.csv").open(newline="") as f:
            recorded = list(csv.reader(f))
        self.assertEqual(rows, [[int(x) for x in row] for row in recorded[1:]])

    def test_mutations(self):
        for trace, reason in [
                ([(0, 1), (1, 0)], "decision missing"),
                ([(1, 0), (1, 1)], "too many workers"),
                ([(0, 0), (1, 0)], "duplicate or missing task")]:
            with self.assertRaisesRegex(AssertionError, reason):
                study.check(trace, 1, 1, 1, 1, False)

    def test_cancellation_and_refusal(self):
        self.assertEqual(study.schedule(3, 1, 1, 0, reply=False), [(0, 0), (1, 1), (2, 2)])
        for t in [0, 1, 4]:
            with self.assertRaisesRegex(AssertionError, "decision missing"):
                study.check([(t, 0)], 0, 1, 1, 1, False, reply=False)
        for hold in (True, False):
            full = study.schedule(5, 5, 2, 4, hold=hold)
            for stop in (0, 1, 3, 4, 5, 10):
                trace = study.schedule(5, 5, 2, 4, hold=hold, cancel_at=stop)
                self.assertEqual(trace, [event for event in full if event[0] < stop])
                study.check(trace, 5, 5, 2, 4, hold, cancel_at=stop)
                with self.assertRaisesRegex(AssertionError, "start after cancellation"):
                    study.check(trace + [(stop, 9)], 5, 5, 2, 4, hold, cancel_at=stop)

    def test_invalid_inputs(self):
        for args in [(1, 1, 0, 1), (1, 1, 1, -1), (-1, 2, 1, 3)]:
            with self.assertRaises(ValueError):
                study.schedule(*args)


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1])
