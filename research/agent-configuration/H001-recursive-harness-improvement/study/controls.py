"""Post-fit M21 sensitivity. Inputs to selection are exclusively the fitting table."""

import importlib.util
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("evaluate", HERE / "evaluate.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
S = V.S
E = S.E
FILE = S.DATA / "controls-20261214.json"
ARMS = ("loss", "two", "independent")


def control(train, dev, arm, seed):
    assert arm in ARMS
    rng = random.Random(seed)
    ops = random.Random(10000 + seed)
    state = S.START
    visits = []
    for i in range(S.SLOTS):
        proposal = S.START if not i else S.propose(state, "recursive", rng, ops, *train)
        t = S.score(proposal[0], train[0])
        keep = t >= S.score(state[0], train[0])
        visits.append(
            dict(seed=seed, slot=i, table=list(proposal[0]), train=t, dev=S.score(proposal[0], dev[0]))
        )
        op = "one" if not i else proposal[1] if arm == "independent" else arm
        state = (proposal[0] if keep else state[0], op)
    return visits


def fit():
    groups = E.groups("fit")
    train, dev = [S.costs([r for r in groups if r["split"] == k]) for k in ("train", "dev")]
    rows = {}
    for arm in ARMS:
        rows[arm] = []
        for seed in range(S.SEEDS):
            v = control(train, dev, arm, seed)
            other = S.trajectory(train, dev, "recursive", seed)
            assert v[1]["table"] == other[1]["table"]
            if arm == "independent":
                for a, b in zip(v, other, strict=True):
                    assert a["table"] == b["table"]
                    if not b["take"]:
                        break
            rows[arm].append(S.choose(v))
    return S.encode(
        dict(
            selections=rows,
            code=E.T.digest(Path(__file__).read_bytes()),
            primary=E.T.digest((S.DATA / "frozen-20261214.json").read_bytes()),
        )
    )


def score():
    lock = fit()
    assert lock == FILE.read_bytes()
    rows = json.loads(lock)["selections"]
    primary = json.loads((S.DATA / "frozen-20261214.json").read_bytes())["policies"]
    test = E.groups("test")
    recursive = V.collect(test, [r["table"] for r in primary if r["strategy"] == "recursive"])
    values = {name: V.collect(test, [r["table"] for r in group]) for name, group in rows.items()}
    return dict(
        transfer=values,
        contrast={k: V.paired(recursive, v) for k, v in values.items()},
        digest=E.T.digest(lock),
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["lock"]:
        with FILE.open("xb") as f:
            f.write(fit())
        print(FILE.name, E.T.digest(FILE.read_bytes()))
    elif sys.argv[1:] == ["score"]:
        print(json.dumps(score(), indent=2, sort_keys=True))
    else:
        raise SystemExit("choose lock or score")
