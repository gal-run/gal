"""Read-only comparison of event and capacity windows using studies 001 to 003."""
from dataclasses import dataclass
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/"002-when-can-a-cloud-lend"), str(ROOT/"003-when-can-work-start")]
from study import debit
from experiment import budget
from bounds import Counter, limits


@dataclass(frozen=True)
class Period:
    clock: str
    start: int
    end: int

    def __post_init__(self):
        if (type(self.clock) is not str or not self.clock.strip() or type(self.start) is not int
                or type(self.end) is not int or self.end <= self.start):
            raise ValueError("empty or invalid half-open period")


@dataclass(frozen=True)
class Reading:
    period: Period
    unit: str
    counter: Counter


@dataclass(frozen=True)
class Selection:
    period: Period
    ticks: int

    def __post_init__(self):
        if (not isinstance(self.period, Period) or type(self.ticks) is not int
                or not 0 <= self.ticks <= self.period.end-self.period.start):
            raise ValueError("invalid selection")


def inspect_window(period, unit, expected, readings, selection, cutoff):
    """Input periods must already refer to one clock and one measurement epoch."""
    if not isinstance(period, Period) or type(unit) is not str or not unit.strip():
        raise ValueError("period and unit required")
    expected = tuple(expected)
    if len(set(expected)) != len(expected) or any(type(x) is not str or not x.strip() for x in expected):
        raise ValueError("invalid physical inventory")
    rows = {}
    gaps = False
    for r in readings:
        if r.counter.source in rows:
            raise ValueError("duplicate physical source")
        rows[r.counter.source] = r.counter
        if r.unit != unit or r.period != period:
            gaps = True
    if not expected or set(rows) != set(expected) or gaps or selection is None:
        return None
    if selection.period != period:
        return None
    return limits(period.end-period.start, selection.ticks, cutoff, rows.values())


def residual(cpu, memory, cost, accepted, *, eligible):
    """One site, one tick. Inputs exclude the accepted claims deducted here.
    A resource tuple is (capacity, peak, observed, growth, horizon).
    Each accepted claim has a unique ID, resource pair and verified return flag.
    """
    if eligible is False:
        return 0
    if eligible is not True or cpu is None or memory is None or cost is None or accepted is None:
        return None
    if len(cost) != 2 or any(type(v) is not int or v <= 0 for v in cost):
        raise ValueError("positive per-site job costs required")
    if len(cpu) != 5 or len(memory) != 5:
        raise ValueError("incomplete resource input")
    free = budget(*cpu), budget(*memory)
    if None in free:
        return None
    seen = set()
    for key, claim, returned in accepted:
        if type(key) is not str or not key.strip() or key in seen:
            raise ValueError("duplicate or missing claim identity")
        if len(claim) != 2 or any(type(v) is not int or v < 0 for v in claim):
            raise ValueError("invalid claim")
        seen.add(key)
        if returned is not True:
            free = debit(free, claim)
            if free is None:
                return None
    return min(a//b for a,b in zip(free,cost))


def classify(selected, interval):
    """A count concerns retrospective opportunity, never permission to allocate."""
    if interval is None or selected is None:
        return "unknown"
    low, high = interval
    if (any(type(v) is not int for v in (low, high, selected))
            or not 0 <= low <= high <= selected):
        raise ValueError("inconsistent count")
    if not selected:
        return "untested"
    if low:
        return "forced"
    return "excluded" if high == 0 else "unresolved"


def ratio(selected, interval):
    if interval is None or selected is None:
        return "unknown"
    low, high = interval
    if (any(type(v) is not int for v in (low, high, selected))
            or not 0 <= low <= high <= selected):
        raise ValueError("inconsistent count")
    if not selected:
        return "untested"
    if low == selected:
        return "always"
    return "violated" if high < selected else "unresolved"
