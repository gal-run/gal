#!/usr/bin/env python3
"""Counts configurations by brute force and compares with the formula X^T * S^(O*T): python3 study/count.py. For small numbers it builds every configuration, runs every model on it, and counts how many can be told apart."""
import itertools, json, sys


def places(O, n): return [p for k in range(n) for p in itertools.product(range(O), repeat=k)]  # where the model is asked: lists of fewer than n answers


def told_apart(X, O, S, n):
    """The number of configurations that differ in the run of at least one model. An event is the answer and what came of it."""
    P = places(O, n); models = list(itertools.product(itertools.product(range(O), repeat=X), repeat=n)); seen = set()
    for g in itertools.product(range(X), repeat=len(P)):
        for c in itertools.product(range(S), repeat=len(P) * O):
            G, C = dict(zip(P, g)), dict(zip(itertools.product(P, range(O)), c)); runs = []
            for m in models:
                h, answers = [], ()
                for step in range(n): o = m[step][G[answers]]; h.append((o, C[answers, o])); answers += (o,)
                runs.append(tuple(h))
            seen.add(tuple(runs))
    return len(seen)


def formula(X, O, S, n): T = sum(O ** k for k in range(n)); return X ** T * S ** (O * T)


if __name__ == "__main__":
    rows = [{"inputs": X, "answers": O, "outcomes": S, "steps": n, "counted": told_apart(X, O, S, n), "formula": formula(X, O, S, n)} for X, O, S, n in ((2, 2, 2, 1), (3, 2, 2, 1), (2, 3, 2, 1), (2, 2, 3, 1), (2, 2, 2, 2), (3, 2, 2, 2))]
    [print(r) for r in rows]
    if sys.argv[1:]: json.dump(rows, open(sys.argv[1], "w"), indent=1)
    assert all(r["counted"] == r["formula"] for r in rows)
