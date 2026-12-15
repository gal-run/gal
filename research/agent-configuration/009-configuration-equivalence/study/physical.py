"""Materialize every distinct nonidentity rename used by either translation policy."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equivalence as E
import collect as C
L = E.L
RESULT = E.DATA / "materialized-20261215.jsonl"


def mask(shape):
    return sum(1 << i for i, v in enumerate(shape) if v != "-")


def renamed(shape):
    return any(c not in ("-", str(i)) for i, c in enumerate(shape))


def requested(table, plans):
    need = {}
    for rec in plans:
        for key in ("smallest", "retain"):
            s = rec[key]
            if s is None:
                continue
            mode = rec["destination"]
            want = table[rec["source"]][rec["layout"]]
            if renamed(s):
                assert need.setdefault((mode, s), want) == want
            else:
                assert table[mode][mask(s)] == want
    return need


def materialize(args, need):
    cases = sorted(s for m, s in need if m == args.mode)
    assert cases
    args.out.mkdir(parents=True, exist_ok=True)
    command = C.command(args.lab, args.mode, args.workers, args.new, None)
    for start in range(0, len(cases), 24):
        block = cases[start:start+24]
        path = args.out / f"{args.mode}-{start:03d}.json"
        if path.exists():
            saved = json.loads(path.read_text())
            assert [row["shape"] for row in saved] == block
            continue
        jobs = [[mask(s), i, s] for s in block for i in range(4)]
        responses = C.stream(command, jobs)
        records = []
        for idx, s in enumerate(block):
            chunk = responses[4*idx:4*idx+4]
            assert all(not row["fallback"] and "budget" not in row for row in chunk)
            records.append(dict(mode=args.mode, shape=s, trace=[row["tags"] for row in chunk]))
        with path.open("x") as f:
            print(L.canonical(records), file=f)
        print(args.mode, start + len(block), len(cases), flush=True)


def read(need):
    got = {}
    for line in RESULT.read_text().splitlines():
        rec = json.loads(line)
        key = rec["mode"], rec["shape"]
        assert key not in got
        got[key] = tuple(rec["trace"])
    assert set(got) == set(need)
    misses = [k for k in need if need[k] != got[k]]
    print("M43 materialized", len(got), "distinct renamed layouts in", 4*len(got),
          "observations. Differences", len(misses))
    assert not misses, misses[:3]


if __name__ == "__main__":
    plans = [json.loads(row) for row in E.PLANS.read_text().splitlines()]
    need = requested(E.measured(), plans)
    if sys.argv[1:2] == ["observe"]:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("mode", choices=E.PROFILES)
        parser.add_argument("lab")
        parser.add_argument("out", type=Path)
        parser.add_argument("--workers", type=int, default=4)
        parser.add_argument("--new")
        materialize(parser.parse_args(sys.argv[2:]), need)
    else:
        if sys.argv[1:2] == ["pack"]:
            with RESULT.open("x") as f:
                for path in sorted(Path(sys.argv[2]).glob("*.json")):
                    for rec in json.loads(path.read_text()):
                        print(L.canonical(rec), file=f)
        read(need)
