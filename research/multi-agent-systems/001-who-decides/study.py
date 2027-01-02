"""Generate the complete table defined in PROTOCOL.md. No network or model."""
import csv
import itertools
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from coordination import select

WIDTHS = (1, 2, 4, 8)
DELAYS = (0, 1, 2, 4, 8)


def schedule(a, b, width, delay, *, hold=False, reply=True, cancel_at=None):
    """A trace consists of (start tick, task id) pairs. Ids from a onward wait."""
    if width <= 0 or min(a, b, delay) < 0 or (cancel_at is not None and cancel_at < 0):
        raise ValueError("need a positive width and nonnegative counts and times")
    free = list(range(a))
    waiting = list(range(a, a + b))
    events, tick = [], 0
    while free or waiting:
        if cancel_at is not None and tick >= cancel_at:
            break
        if tick == delay and reply:
            free.extend(waiting)
            waiting.clear()
        if not hold or tick >= delay:
            selected, _, _ = select(((str(task), 1) for task in free), width, width)
            events.extend((tick, int(task)) for task in selected)
            del free[:len(selected)]
        if not reply and not free:
            break
        tick += 1
    return events


def check(trace, a, b, width, delay, hold, reply=True, cancel_at=None):
    counts = {}
    for start, task in trace:
        if cancel_at is not None and start >= cancel_at:
            raise AssertionError("start after cancellation")
        if start < 0 or (hold and start < delay):
            raise AssertionError("outside permitted time")
        if task >= a and (not reply or start < delay):
            raise AssertionError("decision missing")
        counts[start] = counts.get(start, 0) + 1
        if counts[start] > width:
            raise AssertionError("too many workers")
    actual = sorted(task for _, task in trace)
    eligible = set(range(a + (b if reply else 0)))
    if len(set(actual)) != len(actual) or not set(actual) <= eligible or (
            cancel_at is None and set(actual) != eligible):
        raise AssertionError("duplicate or missing task")
    return max(counts, default=-1) + 1


def row(a, b, width, delay):
    free = schedule(a, b, width, delay)
    paused = schedule(a, b, width, delay, hold=True)
    finish = check(free, a, b, width, delay, False)
    held = check(paused, a, b, width, delay, True)
    early = sum(start < delay for start, _ in free)
    # Capacity.ticks gives an independent decision procedure for every deadline.
    def feasible(t):
        return t >= delay and a + b <= width * t and b <= width * (t - delay)
    if not feasible(finish) or feasible(finish - 1):
        raise AssertionError("missed earliest feasible deadline")
    if held != delay + (a + b + width - 1) // width or held < finish:
        raise AssertionError("hold bound")
    if early != min(a, width * delay):
        raise AssertionError("idle early slot")
    if (not a or not delay) and held != finish:
        raise AssertionError("unexpected saving")
    check(schedule(a, b, width, delay, reply=False), a, b, width, delay, False, reply=False)
    return [a, b, width, delay, early, finish, held, held - finish]


def rows():
    for case in itertools.product(range(11), range(1, 11), WIDTHS, DELAYS):
        yield row(*case)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["independent", "dependent", "workers", "reply", "early", "finish", "hold", "saved"])
    writer.writerows(rows())
