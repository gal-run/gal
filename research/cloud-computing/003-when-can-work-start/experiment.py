"""Independent trace enumeration, formal oracle comparison and reproducible tables."""
import csv
from collections import Counter as Counts
from io import StringIO
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import Counter, limits, witness


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def raw(n, caps):
    """No threshold formula here. Count hits column by column for every trace."""
    seen, count = {}, 0
    for matrix in product(*(list(product(range(c+1), repeat=n)) for c in caps)):
        count += 1
        totals = tuple(map(sum, matrix))
        loads = list(map(sum, zip(*matrix)))
        for q in range(1, sum(caps)+1):
            hits = 0
            for m in range(n+1):
                if m:
                    hits += loads[m-1] >= q
                lo, hi = seen.get((totals, q, m), (n, 0))
                seen[totals, q, m] = min(lo, hits), max(hi, hits)
    return seen, count


def choices(n, cap, ranges):
    for lo in range(n*cap+1):
        for hi in range(lo, n*cap+1 if ranges else lo+1):
            yield lo, hi


def check_witness(n, m, q, rows, expected, upper):
    matrix = witness(n, m, q, rows, upper=upper)
    require(set(matrix) == {r.source for r in rows}, "source mismatch")
    for r in rows:
        v = matrix[r.source]
        require(len(v) == n and all(0 <= x <= r.cap for x in v), "cap violated")
        require(r.low <= sum(v) <= r.high, "total violated")
    hits = sum(sum(column) >= q for column in list(zip(*matrix.values()))[:m])
    require(hits == expected, "endpoint witness failed")


def entry(n, m, q, rows, traces, oracle, summary):
    key = "/".join(f"{r.cap}.{r.low}.{r.high}" for r in rows)
    values = [traces[total, q, m] for total in
              product(*(range(r.low, r.high+1) for r in rows))]
    expected = min(x[0] for x in values), max(x[1] for x in values)
    lo, hi = limits(n, m, q, rows)
    require((lo, hi) == expected == oracle.pop((n, key, q, m)), "formal or trace disagreement")
    for endpoint in (False, True):
        check_witness(n, m, q, rows, expected[int(endpoint)], endpoint)
    combined = Counter("pooled", sum(r.cap for r in rows),
                       sum(r.low for r in rows), sum(r.high for r in rows))
    a, b = limits(n, m, q, [combined])
    require(a <= lo <= hi <= b, "loss of identity narrowed bounds")
    kind = "exact" if all(r.low == r.high for r in rows) else "interval"
    group = summary[kind]
    group["inputs"] += 1
    group["point"] += lo == hi
    group["positive" if lo else ("zero" if not hi else "unresolved")] += 1
    group["identity_helps"] += (a, b) != expected
    group["empty_event"] += m == 0
    return n, key, q, m, lo, hi, a, b


def halves():
    out = StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["a1","b1","a2","b2","q","low","high","split_low","split_high"])
    stats = Counts()
    for a, b, c, d, q in product(range(3), range(5), range(3), range(5), range(1,4)):
        def compute(n, x, y):
            return limits(n, n, q, [Counter("A", 1, x, x), Counter("B", 2, y, y)])
        lo, hi = compute(4, a+c, b+d)
        s, t = compute(2, a, b)
        u, v = compute(2, c, d)
        require(lo <= s+u <= t+v <= hi, "time refinement widened bounds")
        stats["inputs"] += 1
        stats["time_helps"] += (lo, hi) != (s+u, t+v)
        stats["point_before"] += lo == hi
        stats["point_after"] += s+u == t+v
        w.writerow([a,b,c,d,q,lo,hi,s+u,t+v])
    return stats, out.getvalue()


def study(path):
    oracle = {}
    for n, key, q, m, lo, hi in csv.reader(path.read_text().splitlines()):
        idx = (int(n), key, int(q), int(m))
        require(idx not in oracle, "duplicate reference case")
        oracle[idx] = int(lo), int(hi)
    out = StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["n","cap.low.high","threshold","selected","lower","upper","pooled_lo","pooled_hi"])
    stats = {"matrices":0, "exact":Counts(), "interval":Counts(), "oracle":len(oracle)}
    for n in range(1,5):
        for caps in ((1,1), (1,2), (2,2), (1,1,1)):
            traces, count = raw(n, caps)
            stats["matrices"] += count
            ranges = n <= 3 and caps == (1,2)
            for intervals in product(*(choices(n, c, ranges) for c in caps)):
                rows = [Counter(str(i), c, *intervals[i]) for i,c in enumerate(caps)]
                for q, m in product(range(1,sum(caps)+1), range(n+1)):
                    w.writerow(entry(n, m, q, rows, traces, oracle, stats))
    require(not oracle, "unused reference rows")
    stats["split"], split = halves()
    require(stats["exact"]["identity_helps"] and stats["split"]["time_helps"], "no strict improvement")
    text = json.dumps(stats, indent=2, sort_keys=True) + "\n"
    print(text, end="")
    return {"cases-20270101.csv":out.getvalue(), "split-20270101.csv":split, "summary-20270101.json":text}


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: experiment.py oracle.csv [new-directory]")
    outputs = study(Path(sys.argv[1]))
    if len(sys.argv) == 3:
        base = Path(sys.argv[2])
        base.mkdir()
        for name, content in outputs.items():
            (base/name).write_text(content)
    else:
        base = Path(__file__).resolve().parent/"data"
        require({p.name for p in base.iterdir()} == set(outputs), "file set changed")
        for name, content in outputs.items():
            require((base/name).read_bytes() == content.encode(), "changed artifact " + name)
