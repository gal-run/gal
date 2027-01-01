"""Cross-architecture illustration using whole jobs as the common unit."""
import csv
from io import StringIO
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit import Counter, Period, Reading, Selection, classify, inspect_window, ratio, residual

P = Period("ticks",0,4)
UNIT = "places for class X"
LIGHT = (8,6,2,1,1)
TIGHT = (8,6,4,1,1)
COST = (2,3)


def model(tick, horizon_a, horizon_b):
    a = residual(LIGHT, (*TIGHT[:4],horizon_a), COST,
                 [("writer",(1,1),tick < 2)], eligible=True)
    b = residual((*TIGHT[:4],horizon_b), LIGHT, (3,2),
                 [("copy",(1,1),tick >= 2)], eligible=True)
    return a,b


def cases():
    out = StringIO()
    w = csv.writer(out,lineterminator="\n")
    w.writerow(["return_a","return_b","need","places_a","places_b","coarse_min","coarse_max","observed"])
    for ha in (1,2):
        for hb in (1,2):
            slots = [model(t,ha,hb) for t in range(4)]
            values = list(zip(*slots))
            rows = [Reading(P,UNIT,Counter(name,1,sum(v),sum(v))) for name,v in zip("AB",values)]
            for threshold in (1,2):
                a,b = inspect_window(P,UNIT,["A","B"],rows,Selection(P,4),threshold)
                observed = sum(x+y >= threshold for x,y in slots)
                if not a <= observed <= b:
                    raise ValueError("aggregate excluded the observed trace")
                w.writerow([ha,hb,threshold,*["".join(map(str,v)) for v in values],a,b,observed])
    return out.getvalue()


class Contract(unittest.TestCase):
    def test_staggered(self):
        self.assertEqual([model(t,1,1) for t in range(4)], [(1,0),(1,0),(0,1),(0,1)])
        self.assertEqual(model(0,2,1),(0,0))
        self.assertEqual(model(3,1,2),(0,0))

    def test_claim(self):
        for confirmed in (None,False,1,True):
            free = residual(LIGHT,TIGHT,COST,[("same-tick",(1,1),confirmed)],eligible=True)
            self.assertEqual(free, int(confirmed is True), "unconfirmed return counted")
        with self.assertRaisesRegex(ValueError, "claim identity"):
            residual(LIGHT,TIGHT,COST,[("x",(1,1),True),("x",(1,1),False)],eligible=True)
        self.assertIsNone(residual(LIGHT,TIGHT,COST,[("big",(6,1),False)],eligible=True))

    def test_uncertain(self):
        self.assertIsNone(residual(LIGHT,TIGHT,COST,[],eligible=None))
        self.assertIsNone(residual(LIGHT,(*TIGHT[:4],None),COST,[],eligible=True))
        self.assertEqual(residual(None,None,None,None,eligible=False),0)

    def test_clocks_and_units(self):
        def read(period=P,unit=UNIT):
            return Reading(period,unit,Counter("A",1,4,4))
        def run(rows, selection=Selection(P,4)):
            return inspect_window(P,UNIT,["A"],rows,selection,1)
        self.assertEqual(run([read()]),(4,4))
        self.assertIsNone(run([read(Period("ticks",4,8))]),"nonconcurrent reading joined")
        self.assertIsNone(run([read(Period("other",0,4))]))
        self.assertIsNone(run([read(unit="vCPUs")]))
        self.assertIsNone(run([read()],Selection(Period("ticks",1,5),4)))
        self.assertIsNone(run([read()],None))
        self.assertIsNone(run([]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            run([read(),read()])
        with self.assertRaisesRegex(ValueError, "inventory"):
            inspect_window(P,UNIT,["A","A"],[read()],Selection(P,4),1)
        with self.assertRaises(ValueError):
            Selection(P,5)

    def test_distinct_questions(self):
        self.assertEqual(classify(4,(0,2)),"unresolved")
        self.assertEqual(classify(4,(1,2)),"forced")
        self.assertEqual(ratio(4,(1,2)),"violated")
        for f in (classify,ratio):
            self.assertEqual(f(None,None),"unknown")
            self.assertEqual(f(0,(0,0)),"untested")
            with self.assertRaises(ValueError):
                f(3,(3,4))


def verify_oracle(log):
    seen = set()
    names = {"existsCases","allCases","concurrent","empty"}
    for line in log.splitlines():
        if line.startswith("row "):
            m,a,b,x,y = line[4:].split(",")
            key = tuple(map(int,(m,a,b)))
            m,a,b = key
            if key in seen or (classify(m,(a,b)),ratio(m,(a,b))) != (x,y):
                raise ValueError("Lean comparison failed")
            seen.add(key)
        else:
            name, ax = line.split(" depends on axioms: ")
            names.remove(name.strip("'"))
            if set(ax[1:-1].split(", ")) - {"propext","Classical.choice","Quot.sound"}:
                raise ValueError("unexpected axiom")
    if names or seen != {(m,a,b) for m in range(9) for b in range(m+1) for a in range(b+1)}:
        raise ValueError("incomplete proof record")
    print(len(seen),"event intervals agree with Lean")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--cases":
        print(cases(), end="")
    elif len(sys.argv) == 3 and sys.argv[1] == "--verify":
        verify_oracle(Path(sys.argv[2]).read_text())
        if cases().encode() != (HERE/"data/placements-20270101.csv").read_bytes():
            raise SystemExit("changed case table")
    else:
        unittest.main(verbosity=2)
