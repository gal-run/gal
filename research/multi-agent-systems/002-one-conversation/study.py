"""Compare resource policies on the original, frozen, one-decision inputs."""
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from coordination import Snapshot
from team import Policy


def finish(a, b, width, delay, separate):
    waiting, available = list(range(a, a + b)), list(range(a))
    completed = set()
    policy = Policy(width, 2)
    for t in range(delay + a + b + 1):
        if t == delay:
            available.extend(waiting)
            waiting.clear()
        pending = int(bool(waiting))
        free = (policy.places(pending=pending) if separate
                else Snapshot(width, pending=pending).places())
        for task in available[:free]:
            if task in completed or (task >= a and t < delay):
                raise AssertionError('duplicate or early task')
            completed.add(task)
        del available[:free]
        if len(completed) == a + b:
            return t + 1
    raise AssertionError('did not finish')


def rows():
    with (ROOT / '001-who-decides/data/2027-01-01.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            a, b, w, d, bound, hold = [int(row[k]) for k in (
                'independent', 'dependent', 'workers', 'reply', 'finish', 'hold')]
            split = finish(a, b, w, d, True)
            reserve = finish(a, b, w, d, False)
            if not (bound == split <= reserve <= hold):
                raise AssertionError((row, split, reserve))
            yield (a, b, w, d, bound, split, reserve)


def table():
    """Keep the individual inputs in the original table. Report every case by width."""
    totals = {}
    for _, _, w, _, bound, split, reserve in rows():
        counts = totals.setdefault(w, [0, 0, 0, 0])
        counts[0] += 1
        counts[1] += split == bound
        counts[2] += reserve == bound
        counts[3] = max(counts[3], reserve - bound)
    return totals


if __name__ == '__main__':
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['workers', 'cases', 'separate_optimal', 'reserved_optimal', 'largest_delay'])
    for width, counts in sorted(table().items()):
        writer.writerow([width, *counts])
