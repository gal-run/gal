"""Reproduce the fixed design using direct enumeration and the independent Lean table."""
import csv
import io
import json
from itertools import combinations_with_replacement, product
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
A, B = (1, 0, 1), (0, 1, 1)
MENUS = {
    "flexible": [(A, B), (A, B)],
    "pinned": [(A,), (B,)],
    "mixed": [(A, (0, 2, 1)), ((1, 0, 0),), (B,)],
}
ROOM = list(product(range(3), repeat=3))


def check_proof(log):
    needed = set("allStates order leastWorld gap maximumSpec extension prune debit serial lastPlace rejectStale retained earlyReturn".split())
    for line in log.splitlines():
        m = re.fullmatch(r"'Decision\.(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^]]+)\])", line)
        if not m or (m[2] and set(m[2].split(", ")) - {"propext", "Classical.choice", "Quot.sound"}):
            raise ValueError("unexpected Lean output")
        needed.remove(m[1])
    if needed:
        raise ValueError("missing axiom report")


def fits(cost, room):
    return all(x <= y for x, y in zip(cost, room, strict=True))


def count(menu, left, right):
    minimum = tuple(map(min, left, right))
    options = [range(len(row) + 1) for row in menu]
    now = first = second = no_shared = 0
    best_l = set()
    best_r = set()
    for chosen in product(*options):
        take = [row[i-1] for row, i in zip(menu, chosen) if i]
        total = tuple(sum(c[j] for c in take) for j in range(3))
        n = len(take)
        l, r = fits(total, left), fits(total, right)
        if (l and r) != fits(total, minimum):
            raise ValueError("reduction failed")
        if l and r:
            now = max(now, n)
        if l and n >= first:
            best_l = best_l | {chosen} if n == first else {chosen}
            first = n
        if r and n >= second:
            best_r = best_r | {chosen} if n == second else {chosen}
            second = n
        if fits(total[:2], minimum[:2]):
            no_shared = max(no_shared, n)
    remaining, greedy = minimum, 0
    for row in menu:
        for vector in row:
            if fits(vector, remaining):
                remaining = tuple(x-y for x, y in zip(remaining, vector))
                greedy += 1
                break
    low, high = sorted([first, second])
    if not greedy <= now <= low <= high or no_shared < now:
        raise ValueError("invalid order")
    disjoint = int(low == high and not (best_l & best_r))
    if disjoint != int(low == high and now < low):
        raise ValueError("optimal plan intersection mismatch")
    return now, low, high, no_shared, greedy, disjoint


def produce(oracle):
    lines = io.StringIO()
    writer = csv.writer(lines, lineterminator="\n")
    header = ["menu", "left", "right", "fixed", "adaptive", "possible"]
    writer.writerow(header + ["without_shared", "greedy", "equal_disjoint"])
    table = csv.reader(oracle.splitlines())
    if next(table) != header:
        raise ValueError("wrong oracle schema")
    result = {}
    for name, menu in MENUS.items():
        totals = dict(cases=0, information_helps=0, equal_counts_disjoint=0,
                      shared_omission=0, greedy_loss=0, max_gap=0)
        for i, j in combinations_with_replacement(range(len(ROOM)), 2):
            values = count(menu, ROOM[i], ROOM[j])
            row = [name, i, j, *values]
            if next(table) != list(map(str, row[:6])):
                raise ValueError(f"oracle mismatch in {name},{i},{j}")
            writer.writerow(row)
            now, low, _, no_shared, greedy, disjoint = values
            totals["cases"] += 1
            totals["information_helps"] += low > now
            totals["equal_counts_disjoint"] += disjoint
            totals["shared_omission"] += no_shared > now
            totals["greedy_loss"] += greedy < now
            totals["max_gap"] = max(totals["max_gap"], low-now)
        result[name] = totals
    if next(table, None) is not None:
        raise ValueError("trailing oracle cases")
    return {"cases-20270101.csv": lines.getvalue(),
            "summary-20270101.json": json.dumps(result, indent=2) + "\n"}


if __name__ == "__main__":
    check_proof(Path(sys.argv[1]).read_text())
    files = produce(Path(sys.argv[2]).read_text())
    target = Path(sys.argv[3]) if len(sys.argv) == 4 else None
    if target:
        target.mkdir()
    for name, text in files.items():
        if target:
            (target/name).write_text(text)
        elif (HERE/"data"/name).read_bytes() != text.encode():
            raise ValueError("reproduction mismatch")
    print(files["summary-20270101.json"], end="")
