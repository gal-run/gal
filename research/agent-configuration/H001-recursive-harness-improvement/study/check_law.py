"""Independent small-horizon checks for M26. Enumerate all eight entries, including nil edits."""

from collections import Counter
from fractions import Fraction
from itertools import product
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("expectation", Path(__file__).with_name("expectation.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
S = M.S


def literal(table, op, train):
    # Ordered pairs have the same law as an unordered draw followed by two substitutions.
    cells = range(8)
    values, counts = train
    if op == "two":
        positions = [(i, j) for i in cells for j in cells if i != j]
    elif op == "loss":
        deficits = [100 * counts[k] - values[k][table[k]] for k in cells]
        positions = [(i,) for i in cells if deficits[i] == max(deficits)]
    else:
        assert op == "one"
        positions = [(i,) for i in cells]
    for indexes in positions:
        for shifts in product([1, 2, 3], repeat=len(indexes)):
            copy = list(table)
            for i, change in zip(indexes, shifts, strict=True):
                copy[i] = (table[i] + change) % 4
            yield tuple(copy)


def direct(law, arm, rows, depth):
    train, dev = [S.costs([g for g in rows if g["split"] == stage])[0] for stage in ("train", "dev")]
    mass = Counter()
    start, _ = S.START
    nodes = [(start, "one", start, Fraction(1))]

    def rank(table):
        return S.score(table, dev), S.score(table, train)

    rejected_wins = ties = 0
    for turn in range(depth):
        after = []
        for table, op, chosen, weight in nodes:
            candidates = list(literal(table, op, law.train))
            for q in candidates:
                keep = S.score(q, train) >= S.score(table, train)
                best = max([chosen, q], key=rank)
                rejected_wins += int(not keep and best != chosen)
                ties += int(S.score(q, train) == S.score(table, train) and table != q)
                if arm in ("recursive", "independent"):
                    following = S.OPS if keep or arm == "independent" else [op]
                else:
                    following = ["one" if arm == "fixed" else arm]
                for o in following:
                    after.append((q if keep else table, o, best, weight / (len(candidates) * len(following))))
        nodes = after
    for p, op, best, weight in nodes:
        mass[law.index(p), op, law.index(best)] += weight
    assert sum(mass.values()) == 1
    return mass, rejected_wins, ties


def unpack(states, total):
    mass = Counter()
    for (p, current), row in states.items():
        ops = S.OPS if current == M.MIX else [current]
        for chosen, weight in row.items():
            for o in ops:
                mass[p, o, chosen] += Fraction(weight, total * len(ops))
    return mass


def check():
    law = M.Law()
    rows = S.E.groups("fit")
    wins = ties = 0
    for arm in M.LOCAL:
        states = law.start()
        for depth in (1, 2):
            states = law.step(states, arm)
            literal_mass, w, t = direct(law, arm, rows, depth)
            wins += w
            ties += t
            assert unpack(states, M.DENOM**depth) == literal_mass
    assert wins > 0 and ties > 0
    # Every pair of independent fresh draws, with the witness as the first slot.
    selected, last = Counter(), Counter()
    for i, j in product(range(len(law.tables)), repeat=2):
        selected[max([law.initial, i, j], key=law.ranks.__getitem__)] += 1
        last[max([j, i, law.initial], key=law.training.__getitem__)] += 1
    assert selected == law.random_tables(law.ranks, 2, False)
    assert last == law.random_tables(law.training, 2, True)
    # The distribution fingerprint covers both policies and the operator. Only readout may change.
    for arm in (*M.LOCAL, "random"):
        saved = law.transfer
        before = law.run(arm, 4)
        law.transfer = [0] * len(saved)
        after = law.run(arm, 4)
        assert before["distribution_sha256"] == after["distribution_sha256"]
        assert after["selected_mean"] == after["incumbent_mean"] == 0
        law.transfer = saved
    print("M26 direct two-edit laws, tie handling, independent draws and score isolation passed.")


if __name__ == "__main__":
    check()
