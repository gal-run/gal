"""M21 transfer and M22 exact one-step operator audit. Read the lock, never refit on test."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("search", HERE / "search.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
E = S.E
PRICES = [0, 5, 20]


def performance(groups, table):
    observations = [E.outcome(g, S.ACTIONS[table[g["cell"]]]) for g in groups]
    totals = {k: sum(x[k] for x in observations) for k in observations[0]}
    metrics = {"u" + str(p): mean(S.utility(x, p) for x in observations) for p in PRICES}
    return totals | metrics


def collect(groups, policies):
    by_rep = {name: [g for g in groups if g["project"] == name] for name in E.M.SPLIT["test"]}
    seed_rows = [performance(groups, p) for p in policies]
    macro = {k: mean(r[k] for r in seed_rows) for k in seed_rows[0]}
    proj = {p: mean(performance(gs, tab)["u5"] for tab in policies) for p, gs in by_rep.items()}
    values = [r["u5"] for r in seed_rows]
    return dict(
        mean=macro,
        repo_u5=proj,
        seed_u5=values,
        n=len(groups),
        minimum=min(values),
        median=median(values),
        maximum=max(values),
    )


def paired(a, b):
    delta = {k: a["repo_u5"][k] - b["repo_u5"][k] for k in b["repo_u5"]}
    bv = b["seed_u5"]
    if len(bv) == 1:
        bv = bv * len(a["seed_u5"])
    paired_seeds = [left - right for left, right in zip(a["seed_u5"], bv, strict=True)]
    return dict(
        delta=mean(delta.values()),
        by_repo=delta,
        leave_out={key: mean(v for k, v in delta.items() if k != key) for key in delta},
        win=sum(x > 0 for x in paired_seeds),
        tied=paired_seeds.count(0),
        loss=sum(x < 0 for x in paired_seeds),
        seed_effects=paired_seeds,
    )


def support(table, op, train):
    """Enumerate only candidate tables. The successor operator is irrelevant at horizon one."""
    values, counts = train
    if op == "loss":
        loss = [100 * counts[j] - values[j][a] for j, a in enumerate(table)]
        locations = [(j,) for j in range(S.WIDTH) if loss[j] == max(loss)]
    else:
        assert op in ("one", "two")
        locations = combinations(range(S.WIDTH), 1 if op == "one" else 2)
    for indices in locations:
        options = [[x for x in range(len(S.ACTIONS)) if x != table[j]] for j in indices]
        for new in product(*options):
            candidate = list(table)
            for j, a in zip(indices, new):
                candidate[j] = a
            yield tuple(candidate)


def one_step(train, test):
    """Average over proposals first, then anchors. Accumulate in exact rational arithmetic."""
    v, n = test
    by_op = {}
    for op in S.OPS:
        rows = []
        gains = []
        for i, name in enumerate(S.ACTIONS):
            base = (i,) * S.WIDTH
            old = S.score(base, train[0])
            start = S.score(base, v)
            candidates = list(support(base, op, train))
            assert len(set(candidates)) == len(candidates)
            accepted = [t for t in candidates if S.score(t, train[0]) >= old]
            diff = sum(S.score(t, v) - start for t in accepted)
            gain = Fraction(diff, len(candidates) * sum(n))
            gains.append(gain)
            rows.append(
                dict(
                    anchor=name,
                    exposed=len(candidates),
                    accepted=len(accepted),
                    gain=float(gain),
                    exact=str(gain),
                )
            )
        by_op[op] = dict(gain=float(mean(gains)), exact=str(mean(gains)), anchors=rows)
    return by_op


def path(operator_scores, rows, selected):
    reports = []
    for j in range(S.SLOTS + 1):
        choices = [r["after"] for r in rows if r["slot"] == j] if j < S.SLOTS else [r["op"] for r in selected]
        assert len(choices) == S.SEEDS
        gain = mean(Fraction(operator_scores[k]["exact"]) for k in choices)
        effect = gain - Fraction(operator_scores["one"]["exact"])
        reports.append(
            dict(
                slot=j if j < S.SLOTS else "chosen",
                frequency=dict(Counter(choices)),
                gain=float(gain),
                effect=float(effect),
                exact_effect=str(effect),
            )
        )
    return reports


def audit(train, test, trace, selected):
    rows = [r for r in trace if r["strategy"] == "recursive"]
    final = [r for r in selected if r["strategy"] == "recursive"]
    stats = S.costs(train)
    ops = one_step(stats, S.costs(test))
    without = {}
    for skip in E.M.SPLIT["test"]:
        small = one_step(stats, S.costs([g for g in test if g["project"] != skip]))
        without[skip] = path(small, rows, final)[-2]["effect"]
    return dict(operators=ops, path=path(ops, rows, final), omit=without)


def evaluate():
    lock = S.DATA / "frozen-20261214.json"
    frozen, recorded = S.freeze(E.DATA)
    assert frozen == lock.read_bytes()
    assert recorded == (S.DATA / "trace-20261214.jsonl").read_bytes()
    policy = json.loads(frozen)
    trace = [json.loads(x) for x in recorded.splitlines()]
    meta = json.loads((E.DATA / "test-meta-20261214.json").read_text())
    assert meta["lock"] == E.T.digest(frozen)
    test = E.groups("test")
    fit = E.groups("fit")
    train = [r for r in fit if r["split"] == "train"]
    assert not set(g["project"] for g in test) & set(g["project"] for g in fit)
    assert {g["project"] for g in test} == set(E.M.SPLIT["test"])
    policies = policy["policies"]
    sizes = Counter(g["split"] for g in fit + test)
    stats = {a["name"]: collect(test, [a["table"]]) for a in policy["constants"]}
    stats["constant"] = stats[policy["choice"]["name"]]
    search_stats = {}
    for k in S.SEARCHES:
        group = [p for p in policies if p["strategy"] == k]
        stats[k] = collect(test, [p["table"] for p in group])
        rows = [r for r in trace if r["strategy"] == k]
        assert len(rows) == S.SEEDS * S.SLOTS
        counts = [len({tuple(r["table"]) for r in rows if r["seed"] == i}) for i in range(S.SEEDS)]
        search_stats[k] = dict(
            unique_tables=mean(counts),
            changes=sum(r["before"] != r["after"] for r in rows),
            train=mean(r["train"] for r in group) / sizes["train"],
            dev=mean(r["dev"] for r in group) / sizes["dev"],
            start=mean(r["incumbent"] for r in rows if not r["slot"]) / sizes["train"],
            last=mean(r["incumbent"] for r in rows if r["slot"] == S.SLOTS - 1) / sizes["train"],
            distinct_selected=len({tuple(r["table"]) for r in group}),
            selected_actions=dict(Counter(S.ACTIONS[a] for r in group for a in r["table"])),
        )
    diffs = {k: paired(stats["recursive"], stats[k]) for k in ("fixed", "random", "constant")}
    bound = mean(max(S.utility(E.outcome(g, a)) for a in S.ACTIONS) for g in test)
    return dict(
        freeze=E.T.digest(frozen),
        sizes=sizes,
        seeds=S.SEEDS,
        slots=S.SLOTS,
        table_space=len(S.ACTIONS) ** S.WIDTH,
        transfer=stats,
        fit=search_stats,
        contrasts=diffs,
        selected_constant=policy["choice"]["name"],
        audit_oracle_unavailable=bound,
        operators=audit(train, test, trace, policies),
        train_cell=policy["cells"],
        test_cell=Counter(g["cell"] for g in test),
        actual_calls=sum(len(g["proposals"]) for g in fit + test),
    )


if __name__ == "__main__":
    print(json.dumps(evaluate(), sort_keys=True, indent=2))
