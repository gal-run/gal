"""Checks the measuring program against made-up runs whose truth is known, and both programs against the cases that Silence.lean prints."""
import csv
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure
import simulate


def measured(pieces, result, clock=0, more=()):
    """Writes a run, adds rows of calls, and measures it as a reader would."""
    with tempfile.TemporaryDirectory() as folder:
        simulate.write(Path(folder), pieces, result, clock)
        with (Path(folder) / "calls.csv").open("a", newline="") as f:
            csv.writer(f).writerows(more)
        return measure.measure(*measure.read(folder))


class MadeUpRuns(unittest.TestCase):
    def test_the_program_finds_the_truth(self):
        for seed in range(6):
            for begin, patience in (("together", 1.0), ("together", math.inf), ("door", 1.0)):
                with self.subTest(seed=seed, begin=begin, patience=patience):
                    pieces = simulate.made_up(60, seed)
                    calls, log, end, work, silence = result = simulate.run(pieces, 24, begin, patience)
                    out = measured(pieces, result)
                    self.assertEqual(out["calls"], len(calls))
                    self.assertEqual(list(out["tokens"].values()), [sum(c[k] for c in calls) for k in (3, 4, 5)])
                    unfinished = work - out["gpu_seconds"]                 # what the GPU did for answers that were cut off
                    self.assertGreater(unfinished, -0.1, "more work measured than done")
                    self.assertLess(unfinished, 0.1 if patience == math.inf else 3)
                    self.assertAlmostEqual(out["full"], sum(measure.gpu_seconds(dict(zip(("new", "repeated", "written"), c[3:])), simulate.PLAIN)
                                                            for c in calls) / end, delta=0.001)
                    self.assertAlmostEqual(out["under_way"]["mean"], sum(c[2] - c[1] for c in calls) / end, delta=0.06)
                    self.assertEqual(out["pieces"]["answered"], sum(s == "answered" for *_, s in log.values()))
                    self.assertEqual(out["pieces"]["never begun"], len(pieces) - len(log))

    def test_a_record_of_whole_seconds(self):
        pieces = [[(20_000, 0, 100, 3)] + [(2_000, 20_000, 400, 3)] * 3] * 80
        result = simulate.run(pieces, 40, "together", math.inf)
        fine, coarse = measured(pieces, result), measured(pieces, result, clock=1)
        self.assertAlmostEqual(fine["longest_silence"], 40 * 3 / 16, delta=0.1)
        self.assertAlmostEqual(coarse["longest_silence"], fine["longest_silence"], delta=1)
        self.assertAlmostEqual(coarse["full"], fine["full"], delta=0.02)

    def test_what_does_not_count(self):
        pieces = simulate.made_up(60, 1)
        calls, _, end, *_ = result = simulate.run(pieces, 24, "door")
        alone = measured(pieces, result)
        for begin, until, here, message in ((end / 3, end / 2, 0, "work of another service counted as this GPU's"),
                                            (end - 1, end + 5, 1, "a question that was under way at the end counted")):
            mixed = measured(pieces, result, more=[["p000", begin, until, 90_000, 0, 900, here]])
            self.assertEqual((mixed["calls"], mixed["full"]), (alone["calls"], alone["full"]), message)
            self.assertEqual(mixed["whole_run"]["calls"], len(calls) + 1)

    def test_how_sure(self):
        for right, looked, known in ((12, 12, 0.05 ** (1 / 12)), (0, 10, 0.0), (5, 10, 0.2224), (59, 60, 0.9234)):
            self.assertAlmostEqual(measure.at_least(right, looked), known, delta=0.0005)


class AgainstLean(unittest.TestCase):
    cases = [line.split() for line in sys.stdin if line.startswith(("door ", "silence ", "step "))]

    def test_the_door(self):
        rows = [list(map(int, c[1:])) for c in self.cases if c[0] == "door"]
        self.assertEqual(len(rows), 1596)
        for *given, allowed in rows:
            self.assertEqual(simulate.opens(*given), allowed, f"the door differs from the proof at {given}")

    def test_the_silence(self):
        rows = [list(map(int, c[1:])) for c in self.cases if c[0] == "silence"]
        self.assertEqual(len(rows), 54)
        for agents, processors, work, first in rows:                       # equal agents, two calls each, and a third that they never reach
            pieces = [[(1_000, 0, 100, work)] * 2] * (agents + 1)
            calls, *_ = simulate.run(pieces, agents, "together", math.inf, processors)
            answered = max(end for n, begin, end, *_ in calls[:agents])
            asked = min(begin for n, begin, *_ in calls[agents:])
            self.assertEqual(math.ceil(round(asked - answered, 6)), first, f"{agents} agents and {processors} processors are silent for another time than proven")

    def test_in_step_the_number_of_agents_drops_out(self):
        rows = [list(map(int, c[1:])) for c in self.cases if c[0] == "step"]
        self.assertEqual(len(rows), 12)
        for s, c, k, share in rows:                                        # a tick is a hundredth of a second
            for agents in (32, 64, 96):                                    # with fewer than 30 each answer grows at its own top speed and the GPU isn't busy
                call = ((s - 5) * simulate.PLAIN[0] // 100, 0, 5 * simulate.PLAIN[2] // 100, c / 100)
                _, _, end, work, _ = simulate.run([[call] * 5] * agents, agents, "together", math.inf, k)
                self.assertAlmostEqual(1000 * work / end, share, delta=1, msg=f"{agents} agents in step fill the GPU otherwise than proven")

    def test_the_machine_is_lost_and_kept(self):
        pieces = simulate.made_up(60, 2)
        for agents in (16, 24, 44):
            lost, kept = (simulate.run(pieces, agents, begin) for begin in ("together", "door"))
            self.assertEqual(sum(s == "answered" for *_, s in lost[1].values()), 0)
            self.assertLess(len(lost[1]), 60)
            self.assertEqual(len(kept[1]), 60, "the door lost the machine")
            self.assertLess(kept[-1], 1)                                   # nobody stood at the door, and it was short

    def test_a_door_that_looks_seldom(self):
        """The proof speaks of the moment after a look. Eight of 16 agents go in at 0 s and have their answers at 3.5 s. They ask again at 5.5 s. A door
        that looks at 4 s comes in time. One that looks at 5 s comes after 1.5 s of silence, and the machine is gone."""
        pieces = [[(5_000, 0, 150, 2)] * 3] * 16
        for look, begun in ((0, 16), (4, 16), (5, 8)):
            self.assertEqual(len(simulate.run(pieces, 16, "door", look=look)[1]), begun, f"a door that looks every {look} s")

    def test_too_few_agents(self):
        """tooFew: with N agents the GPU is at most N * s / (r + z) full."""
        pieces = simulate.made_up(60, 4)
        for agents in (1, 2, 4):
            calls, _, end, work, _ = simulate.run(pieces, agents, "together", math.inf)
            call = work / len(calls)
            round_trip = sum(b - a for _, a, b, *_ in calls) / len(calls) + sum(w for p in pieces for *_, w in p) / len(calls)
            self.assertLess(agents * call, round_trip)
            self.assertLessEqual(work / end, agents * call / round_trip + 0.02)


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1])
