"""M21. Select a repair program on fitting data only. No model, network or test data required."""

from __future__ import annotations

import argparse
import importlib.util
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SRC = HERE.parents[1] / "E008-preserving-the-requested-change" / "study"
spec = importlib.util.spec_from_file_location("evidence", SRC / "evidence.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
ACTIONS = E.ACTIONS
OPS = ("one", "loss", "two")
SEARCHES = ("random", "fixed", "recursive")
SLOTS = 24
SEEDS = 32
WIDTH = 2 * len(E.T.KINDS)
WITNESS = ACTIONS.index("witness")
START = ((WITNESS,) * WIDTH, "one")


def utility(outcome, price=5):
    return 100 * (outcome["useful"] - outcome["violation"]) - price * outcome["repair"]


def costs(rows):
    """Sufficient statistics. An action for a cell earns the sum over the training cases in it."""
    values = [[0] * len(ACTIONS) for _ in range(WIDTH)]
    counts = [0] * WIDTH
    for group in rows:
        cell = group["cell"]
        counts[cell] += 1
        for i, a in enumerate(ACTIONS):
            values[cell][i] += utility(E.outcome(group, a))
    return values, counts


def score(table, values):
    return sum(row[action] for row, action in zip(values, table, strict=True))


def propose(state, strategy, rng, ops_rng, values, counts):
    """One application of the current candidate's update rule. All acceptance rules are external."""
    if strategy == "random":
        return tuple(rng.randrange(len(ACTIONS)) for _ in range(WIDTH)), "one"
    old, op = state
    assert strategy == "recursive" or strategy == "fixed" and op == "one"
    table = list(old)
    if op == "loss":
        loss = [100 * counts[j] - values[j][a] for j, a in enumerate(old)]
        edits = [rng.choice([j for j, v in enumerate(loss) if v == max(loss)])]
    else:
        edits = rng.sample(range(WIDTH), 1 if op == "one" else 2)
    for j in edits:
        table[j] = rng.choice([a for a in range(len(ACTIONS)) if a != table[j]])
    return tuple(table), ops_rng.choice(OPS) if strategy == "recursive" else "one"


def choose(trace):
    return max(trace, key=lambda t: (t["dev"], t["train"], -t["slot"]))


def trajectory(train, dev, strategy, seed):
    # Separate streams keep the first local edit paired across the fixed and recursive arms.
    rng = random.Random(seed)
    ops_rng = random.Random(10000 + seed)
    values, counts = train
    dev_values, _ = dev
    state = START
    trace = []
    for slot in range(SLOTS):
        parent = state
        proposal = START if slot == 0 else propose(parent, strategy, rng, ops_rng, values, counts)
        earned = score(proposal[0], values)
        take = earned >= score(parent[0], values)
        if take:
            state = proposal
        trace.append(
            dict(
                strategy=strategy,
                seed=seed,
                slot=slot,
                table=list(proposal[0]),
                op=proposal[1],
                train=earned,
                dev=score(proposal[0], dev_values),
                take=take,
                before=parent[1],
                after=state[1],
                incumbent=score(state[0], values),
            )
        )
    return trace


def fit(groups):
    assert {r["split"] for r in groups} == {"train", "dev"}
    train, dev = [costs([r for r in groups if r["split"] == k]) for k in ("train", "dev")]
    trace = []
    selected = []
    constants = []
    for i, a in enumerate(ACTIONS):
        tab = (i,) * WIDTH
        constants.append(
            dict(name=a, slot=i, table=list(tab), train=score(tab, train[0]), dev=score(tab, dev[0]))
        )
    for seed in range(SEEDS):
        for search in SEARCHES:
            rows = trajectory(train, dev, search, seed)
            trace.extend(rows)
            selected.append(choose(rows))
    return dict(
        actions=ACTIONS,
        steps=SLOTS,
        seeds=SEEDS,
        choice=choose(constants),
        constants=constants,
        policies=selected,
        projects=E.M.SPLIT,
        cells=train[1],
    ), trace


def encode(x):
    return (json.dumps(x, sort_keys=True, separators=(",", ":")) + "\n").encode()


def freeze(data):
    result, trace = fit(E.groups("fit", data))
    traces = b"".join(encode(r) for r in trace)
    result.update(
        fit_sha256=E.T.digest((data / "fit-20261214.jsonl").read_bytes()),
        trace_sha256=E.T.digest(traces),
        code_sha256=E.T.digest(Path(__file__).read_bytes()),
    )
    return encode(result), traces


def write(data, out, verify):
    lock, trace = freeze(data)
    out.mkdir(parents=True, exist_ok=True)
    for path, b in ((out / "frozen-20261214.json", lock), (out / "trace-20261214.jsonl", trace)):
        if verify:
            assert path.read_bytes() == b, path
        else:
            with path.open("xb") as f:
                f.write(b)
        print(path.name, E.T.digest(b))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=E.DATA)
    parser.add_argument("--out", type=Path, default=DATA)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    write(args.data, args.out, args.verify)
