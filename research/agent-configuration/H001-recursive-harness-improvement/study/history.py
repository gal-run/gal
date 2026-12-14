"""M23. Transfer observed edit effects or the final policy, or both, to the selection sites."""

from __future__ import annotations

import argparse
import importlib.util
import json
import random
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("evaluate", HERE / "evaluate.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
S = V.S
E = S.E
OUT = S.DATA / "edits-20261214.json"


def reconstruct(steps):
    """Read the training history only. Untried edits have no entry."""
    assert len(steps) == S.SLOTS and all(r["strategy"] == "fixed" for r in steps)
    previous = list(S.START[0])
    current = steps[0]["train"]
    ledger = [{S.WITNESS: 0} for _ in previous]
    for row in steps[1:]:
        table = row["table"]
        (j,) = [i for i, a in enumerate(table) if a != previous[i]]
        value = ledger[j][previous[j]] + row["train"] - current
        assert ledger[j].setdefault(table[j], value) == value
        if row["train"] >= current:
            previous, current = table, row["train"]
        assert current == row["incumbent"]
    return previous, ledger


def adapt(seed, start, values, record):
    rng = random.Random(20000 + seed)
    order = rng.sample(range(S.WIDTH), S.WIDTH)
    state = list(start)
    score = S.score(state, values)
    decisions = []
    for j in order:
        rank = rng.sample(range(len(S.ACTIONS)), len(S.ACTIONS))
        rank.remove(state[j])
        choice = max(rank, key=lambda a: record[j].get(a, 0))
        candidate = state.copy()
        candidate[j] = choice
        trial = S.score(candidate, values)
        decisions.append(dict(cell=j, action=choice, first=rank[0], take=trial >= score, dev=trial))
        if trial >= score:
            state, score = candidate, trial
    return dict(seed=seed, table=state, dev=score, visits=decisions)


def exercise(trace, dev):
    scores, counts = S.costs(dev)
    assert all(r["split"] == "dev" for r in dev)
    results = []
    for seed in range(S.SEEDS):
        rows = [x for x in trace if x["strategy"] == "fixed" and x["seed"] == seed]
        incumbent, ledger = reconstruct(rows)
        offset = random.Random(30000 + seed).randrange(1, S.WIDTH)
        bad = ledger[offset:] + ledger[:offset]
        empty = [{} for _ in ledger]
        evidence = sum(len(x) - 1 for x in ledger)
        for start, initial in (("retained", incumbent), ("witness", S.START[0])):
            for kind, data in (("empty", empty), ("true", ledger), ("shifted", bad)):
                item = adapt(seed, initial, scores, data)
                results.append(item | dict(start=start, history=kind, exposed=evidence, offset=offset))
    return results


def freeze():
    frozen, trace = S.freeze(E.DATA)
    assert (S.DATA / "frozen-20261214.json").read_bytes() == frozen
    dev = [g for g in E.groups("fit") if g["split"] == "dev"]
    policies = exercise([json.loads(x) for x in trace.splitlines()], dev)
    return S.encode(
        dict(fit=E.T.digest(frozen), code=E.T.digest(Path(__file__).read_bytes()), policies=policies)
    )


def score_test():
    data = freeze()
    assert OUT.read_bytes() == data
    rows = json.loads(data)["policies"]
    test = E.groups("test")
    summary = {}
    contrasts = {}
    for start in ("retained", "witness"):
        summary[start] = {}
        for kind in ("empty", "true", "shifted"):
            group = [r for r in rows if r["start"] == start and r["history"] == kind]
            assert len(group) == S.SEEDS
            altered = sum(s["action"] != s["first"] for r in group for s in r["visits"])
            summary[start][kind] = V.collect(test, [r["table"] for r in group]) | dict(changed=altered)
        contrasts[start] = {
            k: V.paired(summary[start]["true"], summary[start][k]) for k in ("empty", "shifted")
        }
    return dict(
        transfer=summary,
        contrast=contrasts,
        observed=statistics.mean(r["exposed"] for r in rows),
        steps=S.WIDTH + 1,
        seeds=S.SEEDS,
        trials=S.WIDTH * S.SEEDS,
        lock=E.T.digest(data),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("lock", "score"))
    op = parser.parse_args().action
    if op == "lock":
        with OUT.open("xb") as f:
            f.write(freeze())
        print(OUT.name, E.T.digest(OUT.read_bytes()))
    else:
        print(json.dumps(score_test(), indent=2, sort_keys=True))
