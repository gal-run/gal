"""Endpoint calculation for one aligned window. No access to live systems."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Counter:
    source: str
    cap: int
    low: int
    high: int


def _check(n, m, threshold, rows):
    if type(n) is not int or n <= 0 or type(threshold) is not int or threshold <= 0:
        raise ValueError("positive integer duration and threshold required")
    if m is not None and (type(m) is not int or not 0 <= m <= n):
        raise ValueError("invalid event duration")
    seen = set()
    capacity = 0
    for row in rows:
        if not isinstance(row, Counter) or type(row.source) is not str or not row.source.strip():
            raise ValueError("missing source identity")
        if row.source in seen:
            raise ValueError("duplicate physical source")
        seen.add(row.source)
        if (any(type(x) is not int for x in (row.cap, row.low, row.high))
                or row.cap <= 0 or not 0 <= row.low <= row.high <= n * row.cap):
            raise ValueError("counter outside its capacity")
        capacity += row.cap
    if rows and threshold > capacity:
        raise ValueError("threshold exceeds physical capacity")
    return capacity


def _dual(n, rows):
    return [Counter(r.source, r.cap, n*r.cap-r.high, n*r.cap-r.low) for r in rows]


def _largest(m, q, rows):
    # For k > 0 the supply divided by k is nonincreasing.
    left, right = 0, m
    while left < right:
        k = (left + right + 1) // 2
        if sum(min(r.high, r.cap*k) for r in rows) >= k*q:
            left = k
        else:
            right = k-1
    return left


def limits(n, m, threshold, counters):
    """Return inclusive (min, max) event ticks at threshold, or None for missing support.

    The caller certifies common time, scope, units and disjoint physical coverage.
    Pass None for an unknown event duration or incomplete source collection.
    An empty event is observable but does not qualify performance.
    """
    rows = tuple(counters) if counters is not None else ()
    capacity = _check(n, m, threshold, rows)
    if not rows or m is None:
        return None
    upper = _largest(m, threshold, rows)
    misses = _largest(m, capacity-threshold+1, _dual(n, rows))
    return m-misses, upper


def _spread(width, start, amount):
    return [((start+amount+j)//width - (start+j)//width) for j in range(width)]


def witness(n, m, threshold, counters, *, upper):
    """Exhibit a matrix for one endpoint, selecting the first m ticks. O(n * sources)."""
    if type(upper) is not bool:
        raise ValueError("select an endpoint")
    rows = tuple(counters) if counters is not None else ()
    pair = limits(n, m, threshold, rows)
    if pair is None:
        raise ValueError("cannot witness missing evidence")
    k = pair[1] if upper else m-pair[0]
    matrix = {}
    offset = 0
    for row in rows if upper else _dual(n, rows):
        amount = min(row.cap*k, row.high)
        values = _spread(k, offset, amount) + _spread(n-k, 0, row.high-amount)
        matrix[row.source] = values if upper else [row.cap-x for x in values]
        offset += amount
    return matrix
