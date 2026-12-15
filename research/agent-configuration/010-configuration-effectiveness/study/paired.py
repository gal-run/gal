"""Issue pairs, whole-project sign checks and exact finite project-resampling distributions."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import comb, lcm


def fraction(n, d):
    return None if not d else round(n/d, 8)


@lru_cache(None)
def draws(n):
    """Multiplicities of the n^n ordered resamples of n project labels."""
    assert 1 <= n <= 9
    def visit(k, left, prefix, ways):
        if k == n-1:
            yield prefix + (left,), ways
        else:
            for size in range(left+1):
                yield from visit(k+1, left-size, prefix+(size,), ways*comb(left, size))
    weights = list(visit(0, n, (), 1))
    assert sum(w for x, w in weights) == n**n and len(weights) == comb(2*n-1, n-1)
    return weights


def quantiles(distribution):
    """First empirical value attaining each 1/40 and 39/40 mass."""
    count = sum(distribution.values())
    answers = []
    mass = 0
    for value in sorted(distribution):
        mass += distribution[value]
        while len(answers) < 2 and mass*40 >= (1, 39)[len(answers)]*count:
            answers.append(round(value, 8))
    assert len(answers) == 2
    return answers


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


@lru_cache(None)
def sensitivity(sizes, effects):
    n = len(sizes)
    assert n and n == len(effects)
    assert all(size and abs(diff) <= size for size, diff in zip(sizes, effects))
    denom = lcm(*sizes)
    scaled = tuple(effect*(denom//size) for effect, size in zip(effects, sizes))
    flips = list(product((-1, 1), repeat=n))
    def extreme(weights):
        return sum(abs(dot(weights, signs)) >= abs(sum(weights)) for signs in flips)
    issues = Counter()
    balanced = Counter()
    for vector, count in draws(n):
        issues[dot(vector, effects)/dot(vector, sizes)] += count
        balanced[dot(vector, scaled)/(denom*n)] += count
    return dict(projects=n, draws=n**n, multisets=len(draws(n)), flips=2**n,
                issue=dict(delta=fraction(sum(effects), sum(sizes)), extreme=extreme(effects),
                           bootstrap=quantiles(issues)),
                equal=dict(delta=fraction(sum(scaled), n*denom), extreme=extreme(scaled),
                           bootstrap=quantiles(balanced)))


def compare(triples):
    """Triples are (project, binary outcome in arm A, binary outcome in arm B)."""
    grouped = defaultdict(list)
    for label, left, right in triples:
        assert type(left) is type(right) is bool
        grouped[label].append((int(left), int(right)))
    if not grouped:
        return {"n": 0}
    def outcomes(values):
        differences = [a-b for a, b in values]
        return dict(n=len(values), left=sum(a for a, _ in values), right=sum(b for _, b in values),
                    wins=differences.count(1), ties=differences.count(0), losses=differences.count(-1),
                    delta=fraction(sum(differences), len(values)))
    labels = sorted(grouped)
    all_rows = [pair for key in labels for pair in grouped[key]]
    sizes = tuple(len(grouped[k]) for k in labels)
    effects = tuple(sum(a-b for a, b in grouped[k]) for k in labels)
    projects = {k: outcomes(grouped[k]) for k in labels}
    for i, key in enumerate(labels):
        projects[key].update(omit_issue=fraction(sum(effects)-effects[i], sum(sizes)-sizes[i]),
                             omit_equal=fraction(sum(v/m for j, (v, m) in enumerate(zip(effects, sizes))
                                                     if j != i), len(labels)-1))
    return outcomes(all_rows) | dict(groups=projects, sensitivity=sensitivity(sizes, effects))
