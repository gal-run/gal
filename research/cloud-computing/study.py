"""Small, deterministic models for Cloud Computing Research, study 001."""
from itertools import product


def require(condition, message):
    if not condition:
        raise ValueError(message)


def amount(pair):
    require(len(pair) == 2 and all(type(n) is int and n >= 0 for n in pair),
            "expected two nonnegative integers")
    return tuple(pair)


def fits(free, demand):
    return all(f >= d for f, d in zip(amount(free), amount(demand)))


def answers(reports, eligible, demand):
    """Count each physical allocation domain once. A conflict needs fresh data."""
    bins = {}
    for name, free in reports:
        if free is None or bins.setdefault(name, amount(free)) != amount(free):
            return None
    if not bins or not eligible or not set(eligible) <= bins.keys():
        return None
    candidates = [bins[name] for name in bins if name in eligible]

    def total(items):
        return tuple(map(sum, zip(*items)))

    return (fits(total(bins.values()), demand), fits(total(candidates), demand),
            any(fits(free, demand) for free in candidates))


def debit(free, request):
    """One serialized claim. There is no distributed locking in the model."""
    if not fits(free, request):
        return None
    return tuple(a - b for a, b in zip(free, request))


def available(before, returned, fresh, confirmed):
    """The returned quantity belongs to an existing claim, once per release."""
    if fresh is not True:
        return None
    amount((before, returned))
    return before + (returned if confirmed is True else 0)


def placements():
    records, summary, decisions = [], [], []
    for mask in ("A", "B", "AB"):
        series = []
        start = len(records)
        for c, m, d, n in product(range(5), repeat=4):
            bins = [("A", (c, m)), ("B", (d, n))]
            result = answers(bins, mask, (2, 2))
            renamed = [("B", (c, m)), ("A", (d, n))]
            swap = mask.translate(str.maketrans("AB", "BA"))
            require(result == answers(renamed, swap, (2, 2)), "labels changed the result")
            cloud, pool, one = result
            require(cloud >= pool >= one, "invalid order")
            code = "".join(str(int(x)) for x in result)
            records.append((mask, c, m, d, n, int(cloud), int(pool), int(one)))
            series.append(code)
        cloud, pool, one = map(sum, list(zip(*records[start:]))[-3:])
        summary.append(dict(allowed=mask, states=len(series), cloud=cloud, pool=pool, one=one,
                            eligibility_loss=cloud-pool, fragmentation_loss=pool-one))
        decisions.append("cases " + "".join(series))
    return records, summary, decisions


def batch(durations, workers, gap):
    """Independent jobs, one worker each, ready at zero. Enumerate tiny inputs only."""
    require(type(workers) is int and workers > 0 and type(gap) is int and gap >= 0
            and durations and all(type(d) is int and d > 0 for d in durations), "invalid batch")

    def evaluate(assignment):
        lengths = [[] for _ in range(workers)]
        for w, t in zip(assignment, durations):
            lengths[w].append(t)
        return max(sum(xs) + max(0, len(xs)-1)*gap for xs in lengths)

    free = [0] * workers
    fifo = []
    for length in durations:
        w = min(range(workers), key=free.__getitem__)
        fifo.append(w)
        free[w] += length + gap
    work = sum(durations)
    paid = work + max(0, len(durations) - workers) * gap
    bound = max(max(durations), (paid + workers-1)//workers)
    elapsed, witness = min((evaluate(s), s) for s in product(range(workers), repeat=len(durations)))
    require(bound <= elapsed <= evaluate(fifo) == max(free) - gap, "time accounting")
    return dict(durations=durations, workers=workers, gap=gap, work=work, paid=paid,
                assignments=workers**len(durations), floor=bound, optimum=elapsed,
                witness=list(witness), fifo=evaluate(fifo), fifo_order=fifo)


def experiment():
    records, summary, decisions = placements()
    batches = [batch([2, 2, 2, 3, 3], 2, g) for g in (0, 1)] + [batch([2, 2, 2], 2, 0)]
    state = dict(before=1, returned=1, request=2)
    state["observations"] = [available(state["before"], state["returned"], fresh, done)
                             for fresh, done in ((True, False), (True, True), (False, True))]
    return records, dict(placements=summary, batches=batches, release=state,
                         comparisons=len(records), size=[2, 2], levels=list(range(5)),
                         min_cpu_percent=95, min_efficiency_percent=90), decisions
