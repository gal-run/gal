"""Integer counterfactuals for one communication-free decision period."""
from itertools import product


def natural(x):
    if type(x) is not int or x < 0:
        raise ValueError("expected a nonnegative integer")


def validate(capacity, quotas, demand):
    for x in (capacity, *quotas, *demand):
        natural(x)
    if len(quotas) != len(demand) or not quotas:
        raise ValueError("inconsistent scheduler identities")
    if sum(quotas) > capacity:
        raise ValueError("overlapping rights")


def local(capacity, quotas, demand):
    """A single decision with disjoint rights and unique jobs."""
    validate(capacity, quotas, demand)
    return sum(min(q,d) for q,d in zip(quotas,demand))


def guaranteed(capacity, quotas, peaks):
    """Return the minimum service at total demand capacity, and an attaining burst."""
    validate(capacity, quotas, peaks)
    if sum(peaks) < capacity:
        raise ValueError("burst unreachable")
    worst = -1
    for subset in product((False,True), repeat=len(peaks)):
        peak = sum(p for p,included in zip(peaks,subset) if included)
        rights = sum(q for q,included in zip(quotas,subset) if included)
        excess = min(capacity,peak)-rights
        if excess > worst:
            worst, chosen = excess, subset
    remaining = capacity
    burst = [0]*len(peaks)
    for first in (True,False):
        for i,p in enumerate(peaks):
            if chosen[i] == first:
                burst[i] = min(p,remaining)
                remaining -= burst[i]
    return capacity-worst, tuple(burst)


def independent(capacity, responses):
    """Exhaustive demand indices. The response for demand zero must be zero."""
    natural(capacity)
    if not responses or not all(responses):
        raise ValueError("missing local response")
    for f in responses:
        for d,v in enumerate(f):
            natural(v)
            if v>d:
                raise ValueError("response exceeds local demand")
    return sum(max(f) for f in responses) <= capacity
