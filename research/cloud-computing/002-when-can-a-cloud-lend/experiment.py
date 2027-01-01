"""Study 002. Exhaustive finite model. Requires only the Python standard library."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
C, P, G = 24, 8, 1
HORIZONS = (1, 2, 4, 8)
STATES = range(P+1)


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def budget(c, p, x, g, h, held=0):
    """Return new capacity only under the paper's assumed bounds and a valid snapshot."""
    values = (c, p, x, g, h, held)
    if any(v is None for v in values):
        return None
    check(all(type(v) is int and v >= 0 for v in values) and x <= p <= c, "invalid state")
    loan = c - min(p, x + g*h)
    check(held <= loan, "old loan exceeds budget")
    return loan - held


def peaks(p, x, g, h):
    """Enumerate all reachable (level, peak) states. Preserve one path per peak."""
    nodes = {(x, x): (x,)}
    for _ in range(h):
        following = {}
        for (level, peak), path in nodes.items():
            for y in range(p+1):
                if y <= level + g:
                    following.setdefault((y, max(y, peak)), path + (y,))
        nodes = following
    return {peak: path for (_, peak), path in nodes.items()}


def shares(pairs):
    """(Credited, reserved) by owner. One owner's burst cannot cover another's deficit."""
    if not pairs or any(n is None for row in pairs for n in row):
        return None
    check(all(type(n) is int and n >= 0 for row in pairs for n in row), "invalid reservation")
    billed = sum(c for c, _ in pairs)
    if not billed:
        return None
    credited = sum(min(c, useful) for c, useful in pairs)
    return credited, billed, 100*credited >= 90*billed


def place(x, y, h, mask):
    check(mask in ("A", "AB"), "invalid eligibility")
    a = budget(C, P, x, G, h)
    b = budget(C, P, y, G, h)
    if a is None or b is None:
        return None
    jobs = a + (b if mask == "AB" else 0)
    busy = x + y + jobs
    return jobs, busy, jobs >= 40 and 100*busy >= 95*2*C


def enumeration():
    traces, pairs, decisions, totals = [], [], [], []
    for h in HORIZONS:
        local = []
        for x in STATES:
            by_peak = peaks(P, x, G, h)
            cap = budget(C, P, x, G, h)
            check(sorted(by_peak) == list(range(x, min(P, x + G*h)+1)), "missing peak")
            check(cap + max(by_peak) == C, "unsafe or unnecessarily small loan")
            for z, path in sorted(by_peak.items()):
                check(max(path) == z and len(path) == h+1 and path[0] == x and
                      all(b <= a + G for a, b in zip(path, path[1:])), "invalid witness")
                for policy, loan in (("fixed", C-P), ("idle", C-x), ("bounded", cap),
                                     ("hindsight", C-z)):
                    local.append((h, x, z, " ".join(map(str,path)), policy, loan,
                                  max(0, loan+z-C), max(0, C-z-loan)))
        traces.extend(local)
        counts = {}
        for policy in ("fixed", "idle", "bounded", "hindsight"):
            selected = [r for r in local if r[4] == policy]
            counts[policy] = dict(peaks=len(selected), risky_starts=len({r[1] for r in selected if r[6]}),
                                  breaches=sum(r[6]>0 for r in selected),
                                  excess=sum(r[6] for r in selected), missed=sum(r[7] for r in selected))
        group = []
        for x in STATES:
            for y in STATES:
                for mask in ("A", "AB"):
                    jobs, busy, passes = place(x,y,h,mask)
                    row = (h, x, y, mask, jobs, busy, str(passes).lower())
                    group.append(row)
                    decisions.append("row " + " ".join(map(str, row)))
        pairs.extend(group)
        by_mask = {}
        for mask in ("A", "AB"):
            subset = [r for r in group if r[3] == mask]
            by_mask[mask] = dict(rows=len(subset), max_jobs=max(r[4] for r in subset),
                      concurrency=sum(r[4]>=40 for r in subset),
                      utilization=sum(r[5]*100 >= 2*C*95 for r in subset),
                      joint=sum(r[6]=="true" for r in subset))
        totals.append(dict(horizon=h, policies=counts, eligibility=by_mask))
    return traces, pairs, decisions, totals


def table(header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    return buf.getvalue()


def artifacts(log):
    traces, pairs, calculated, totals = enumeration()
    lines = log.splitlines()
    check("sorryAx" not in log and "error:" not in log, "proof incomplete")
    reports = [s for s in lines if "axioms" in s]
    expected = ("reaches bounded delay exactLimit oneExtra constant atPeak debit onePlace "
                "slack target twoHosts boundary cannotPool jointRegion noOffset").split()
    check([s.split()[0] for s in reports] == [f"'Lending.{name}'" for name in expected],
          "incomplete axiom audit")
    for line in reports:
        if line.endswith("does not depend on any axioms"):
            continue
        axioms = line.split("depends on axioms: [")[-1].removesuffix("]").split(", ")
        check(set(axioms) <= {"propext", "Classical.choice", "Quot.sound"}, "unreviewed axiom")
    check([s for s in lines if s.startswith("row ")] == calculated, "Lean decisions differ")
    cases = (((20,20),(20,16)), ((20,21),(20,15)), ((20,20),(20,20)))
    summary = dict(protocol_sha256=hashlib.sha256((HERE/"PROTOCOL.md").read_bytes()).hexdigest(),
                   capacity=C, peak=P, rise_per_tick=G, loan_target=40, busy_percent=95,
                   useful_percent=90, one_machine_starts=len(STATES)*len(HORIZONS),
                   peak_cases=len(traces)//4, paired_rows=len(pairs), horizons=totals,
                   example=[dict(h=h, x=3, y=3, decision=place(3,3,h,"AB")) for h in HORIZONS],
                   reservations=[dict(input=q, result=shares(q)) for q in cases])
    return {"peaks-20270101.csv":table("ticks sample peak path policy loan excess missed", traces),
            "pairs-20270101.csv":table("ticks a b eligible jobs busy joint", pairs),
            "results-20270101.json":json.dumps(summary, indent=2) + "\n"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("lean_log", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    for name, text in artifacts(args.lean_log.read_text()).items():
        if args.output:
            with (args.output/name).open("x", encoding="utf-8") as f:
                f.write(text)
        else:
            check((HERE/"data"/name).read_bytes() == text.encode(), "drift in " + name)
        print(name, hashlib.sha256(text.encode()).hexdigest())


if __name__ == "__main__":
    main()
