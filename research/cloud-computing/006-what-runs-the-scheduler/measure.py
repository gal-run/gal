"""Run only locally built programs on fixed inputs. Keep raw repetitions."""
import csv
import json
from pathlib import Path
import random
from statistics import median
import subprocess
import sys

HERE = Path(__file__).resolve().parent
TABLE = HERE.parent/"005-which-requests-fit/data/cases-20270101.csv"
SHAPES = {"full": (0, 40, 20, 20, 40), "shared": (0, 40, 20, 20, 39),
          "mixed": (2, 40, 20, 20, 18), "asymmetric": (2, 40, 10, 30, 16)}
ENGINES = ["Go", "C++", "Python"]
FIELDS = ["round", "order", "engine", "shape", "count", "elapsed_ns"]


def expected(kind, n, a, b, s):
    if kind == 0:
        return min(a+b, s, n)
    # Count each type of accepted request directly instead of building a frontier.
    return max(x+y+u+v for x in range(15) for y in range(15-x)
               for u in range(14) for v in range(14)
               if x+u <= a and 2*y+v <= b and x+y+v <= s)


def invoke(cmd, rows):
    data = "".join(" ".join(map(str, row))+"\n" for row in rows)
    reply = subprocess.run(cmd, input=data, capture_output=True, text=True, timeout=60, check=True)
    values = [tuple(map(int, line.split())) for line in reply.stdout.splitlines()]
    if reply.stderr or len(rows) != len(values) or any(len(v) != 2 or v[1] < 0 for v in values):
        raise RuntimeError("unexpected output")
    return values


def controls(cmd):
    def budget(num):
        return num//9, num//3%3, num%3
    rows, truth = [], []
    with TABLE.open() as f:
        for r in csv.DictReader(f):
            kind = ["flexible", "pinned", "mixed"].index(r["menu"])
            n = (2,2,3)[kind]
            a, b = budget(int(r["left"])), budget(int(r["right"]))
            for room in (tuple(map(min, a, b)), a, b):
                rows.append((kind,n,*room))
            truth.append(tuple(int(r[k]) for k in ("fixed", "adaptive", "possible")))
    counts = [c for c, _ in invoke(cmd, rows)]
    actual = [(c,min(a,b),max(a,b)) for c,a,b in zip(*[iter(counts)]*3, strict=True)]
    if len(truth) != 1134 or actual != truth:
        raise ValueError("count differs from checked study")
    print(Path(cmd[0]).name, len(truth), "comparisons passed")


def measure(go, cpp, out):
    cmds = {"Go": [go], "C++": [cpp], "Python": [sys.executable, "-IBS", str(HERE/"kernel.py")]}
    for cmd in cmds.values():
        controls(cmd)
    rng = random.Random(605)
    data = []
    # A new process for each block. All four warm-ups precede the timed work.
    for idx in range(9):
        order = list(SHAPES)
        rng.shuffle(order)
        for pos, engine in enumerate(ENGINES[idx%3:] + ENGINES[:idx%3]):
            runs = list(SHAPES) + order
            results = invoke(cmds[engine], [SHAPES[k] for k in runs])
            for i, (shape, (count, ns)) in enumerate(zip(runs,results,strict=True)):
                if count != expected(*SHAPES[shape]):
                    raise ValueError("timing answer mismatch")
                if i >= len(SHAPES):
                    data.append([idx+1,pos+1,engine,shape,count,ns])
    with out.open("x") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows(data)


def summarize(path):
    with path.open() as f:
        records = list(csv.DictReader(f))
    expected_set = {(r, m, k) for r in range(1,10) for m in ENGINES for k in SHAPES}
    for row in records:
        r, engine, shape = int(row["round"]), row["engine"], row["shape"]
        expected_set.remove((r,engine,shape))
        if (ENGINES[(int(row["order"])+r-2)%3] != engine or
                int(row["count"]) != expected(*SHAPES[shape]) or int(row["elapsed_ns"]) <= 0):
            raise ValueError("invalid trial")
    if expected_set:
        raise ValueError("missing trials")
    result = {}
    for shape in SHAPES:
        times = {engine: median(int(r["elapsed_ns"]) for r in records
                                if r["engine"] == engine and r["shape"] == shape)
                 for engine in ENGINES}
        result[shape] = {"count": expected(*SHAPES[shape]), "median_ns": times,
                         "go_within_limit": times["Go"] <= 3*min(times["Go"], times["C++"])}
    return result


if __name__ == "__main__":
    if sys.argv[1] == "check":
        controls(sys.argv[2:])
    elif sys.argv[1] == "measure":
        measure(sys.argv[2], sys.argv[3], Path(sys.argv[4]))
    elif sys.argv[1] == "report":
        print(json.dumps(summarize(Path(sys.argv[2])), indent=2))
    else:
        raise SystemExit(2)
