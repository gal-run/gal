"""One-period counterfactual with explicitly named, unique residual places."""
from pathlib import Path
import csv
from io import StringIO
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/"window-audit"), str(HERE.parent/"004-when-can-a-scheduler-act-alone")]
from audit import Counter, Period, Reading, Selection, inspect_window, residual
from quotas import local, guaranteed


def compare(period, offered, ownership, queues):
    """The same period, compatible class and inventory must cover all decisions."""
    if not offered or not queues or set(ownership) != set(queues):
        return None
    places, used, seen = set(), set(), set()
    readings = []
    for source, (epoch, count) in offered.items():
        if epoch != period or count is None:
            return None
        if type(count) is not int or count < 0:
            raise ValueError("invalid count")
        places.update((source,i) for i in range(count))
        if count:
            readings.append(Reading(period,"worker",Counter(source,count,count,count)))
    if period.end-period.start != 1:
        raise ValueError("one decision epoch required")
    quotas,demands = [],[]
    for scheduler,jobs in queues.items():
        epoch,tokens = ownership[scheduler]
        if epoch != period:
            return None
        for token in tokens:
            if token not in places or token in used:
                raise ValueError("missing or repeated place")
            used.add(token)
        for key in jobs:
            if not key or key in seen:
                raise ValueError("invalid or repeated request")
            seen.add(key)
        quotas.append(len(tokens))
        demands.append(len(jobs))
    if used != places:
        return None
    capacity = len(places)
    if capacity:
        check = inspect_window(period,"worker",[x.counter.source for x in readings],
                               readings,Selection(period,1),capacity)
        if check != (1,1):
            return None
    return local(capacity,quotas,demands), min(capacity,len(seen))


def fixture():
    period=Period("decision",0,1)
    sites={}
    for name,cost in [("A",(2,3)),("B",(3,2))]:
        resource=(80,20,15,5,1)
        sites[name]=(period,residual(resource,resource,cost,[],eligible=True))
    rights={s:(period,[(s,i) for i in range(n)]) for s,(_,n) in sites.items()}
    return period,sites,rights


def requests(a,b):
    return {"A":[("job",i) for i in range(a)],"B":[("job",i+a) for i in range(b)]}


def table():
    period,sites,rights=fixture()
    stream=StringIO()
    w=csv.writer(stream,lineterminator="\n")
    w.writerow(["peak","requests_A","requests_B","local","ideal","waiting"])
    for peak in (20,21,22,23,30,40):
        floor,burst=guaranteed(40,[20,20],[peak,peak])
        starts,ideal=compare(period,sites,rights,requests(*burst))
        if starts!=floor or ideal!=40:
            raise ValueError("attaining burst mismatch")
        w.writerow([peak,*burst,starts,ideal,ideal-starts])
    return stream.getvalue()


class Replay(unittest.TestCase):
    def test_extremes(self):
        p,sites,rights=fixture()
        self.assertEqual(compare(p,sites,rights,requests(40,0)),(20,40))
        self.assertEqual(compare(p,sites,rights,requests(22,18)),(38,40))
        self.assertEqual(compare(p,sites,rights,requests(20,20)),(40,40))
        self.assertEqual(compare(p,sites,rights,requests(40,40)),(40,40))

    def test_collision_with_equal_totals(self):
        p,sites,rights=fixture()
        rights["B"][1][0]=rights["A"][1][0]
        with self.assertRaisesRegex(ValueError,"repeated place"):
            compare(p,sites,rights,requests(20,20))

    def test_stale(self):
        p,sites,rights=fixture()
        rights["A"]=(Period("decision",1,2),rights["A"][1])
        self.assertIsNone(compare(p,sites,rights,requests(20,20)))

    def test_missing(self):
        p,sites,rights=fixture()
        sites["A"]=(p,None)
        self.assertIsNone(compare(p,sites,rights,requests(20,20)))

    def test_duplicate(self):
        p,sites,rights=fixture()
        jobs=requests(1,1)
        jobs["B"][0]=jobs["A"][0]
        with self.assertRaisesRegex(ValueError,"repeated request"):
            compare(p,sites,rights,jobs)


if __name__=="__main__":
    if sys.argv[1:]==["--cases"]:
        print(table(),end="")
    else:
        if table().encode()!=(HERE/"data/replay-20270101.csv").read_bytes():
            raise SystemExit("replay changed")
        unittest.main(verbosity=2)
