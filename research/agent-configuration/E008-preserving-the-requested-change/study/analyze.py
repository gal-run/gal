"""Recount M20 from all public replies and real push receipts. Standard library only."""

from __future__ import annotations

import collections
import importlib.util
import itertools
import json
import random
import statistics as stats
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("replay", HERE / "replay.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
E, T = R.E, R.T
ARMS = E.ARMS
METRICS = ("useful", "violation", "rejected_valid")
SEED = 20261214
B = 10000


def summary(rows):
    cols = rows[0].keys()
    sums = {k: round(sum(row[k] for row in rows), 3) for k in cols}
    return dict(n=len(rows), **sums)


def effect(values):
    """Whole-cluster percentile sensitivity and two-sided sign-flip under exchangeability."""
    x = list(values)
    k = len(x)
    rng = random.Random(SEED)
    bootstrap = sorted(sum(rng.choices(x, k=k)) / k for _ in range(B))
    nonzero = [v for v in x if v]
    n = 2 ** len(nonzero)
    extreme = sum(
        abs(sum(a * b for a, b in zip(sign, nonzero))) >= abs(sum(x)) - 1e-12
        for sign in itertools.product([-1, 1], repeat=len(nonzero))
    )
    return dict(
        clusters=k,
        mean=stats.mean(x),
        lo=bootstrap[249],
        hi=bootstrap[9749],
        nonzero=len(nonzero),
        sign_extreme=extreme,
        assignments=n,
        sign_p=extreme / n,
    )


def contrasts(per_project):
    out = {}
    for comparison in ("DE", "DF", "BA", "CA", "DB", "EC", "FC"):
        high, low = comparison
        out[comparison] = {}
        for metric in METRICS:
            paired = {p: (v[high][metric] - v[low][metric]) / v[low]["n"] for p, v in per_project.items()}
            collapsed = [d for p, d in paired.items() if p not in ("click", "jinja")]
            collapsed.append(stats.mean(paired[p] for p in ("click", "jinja")))
            out[comparison][metric] = dict(
                repository=paired, estimate=effect(paired.values()), pallets_combined=effect(collapsed)
            )
    return out


def summarize_groups(groups):
    return {arm: summary([E.outcome(g, *spec) for g in groups]) for arm, spec in ARMS.items()}


def costs(groups):
    calls = [c for g in groups for c in g["proposals"].values()]
    return dict(
        observations=len(groups),
        calls=len(calls),
        redacted=sum(not c["text"] for c in calls),
        **{
            k: round(sum(c[k] for c in calls), 3)
            for k in ("input", "output", "seconds", "cached", "reasoning")
        },
        median_seconds=round(stats.median(c["seconds"] for c in calls), 3),
    )


def timing(receipts):
    rows = [v["push_ms"] for v in receipts]
    return dict(
        pushes=len(rows),
        admitted=sum(x["accepted"] for x in receipts),
        median_ms=round(stats.median(rows), 3),
        total_ms=round(sum(rows), 3),
    )


def results():
    git = R.audit()
    groups = E.groups("fit") + E.groups("test")
    assert len(groups) == len(T.TASKS) * E.M.REPEATS
    per_project = {p: summarize_groups([g for g in groups if g["project"] == p]) for p in T.PINS}
    families = {k: summarize_groups([g for g in groups if T.split(g["task"])[1] == k]) for k in T.KINDS}
    by_rule = {str(k): summarize_groups([g for g in groups if g["rule"] == k]) for k in range(4)}
    observed = {(s["attempt"], s["arm"]): s["accepted"] for s in git if not s["arm"].startswith("control-")}
    for g in groups:
        for arm, spec in ARMS.items():
            assert observed[g["key"], arm] == bool(E.outcome(g, *spec)["admitted"])
        for action in ("notice", "witness"):
            if len(g["proposals"]) > 1:
                assert observed[g["key"], "H-" + action] == bool(E.outcome(g, action)["admitted"])
    controls = {
        c: {
            g: timing([r for r in git if r["arm"] == c and r["gate"] == g])
            for g in ("open", "legacy", "both")
        }
        for c in ("control-gold", "control-restore")
    }
    paired = {
        k: timing([r for r in git if r["arm"] == k])
        for k in [*ARMS, "H-notice", "H-witness"]
        if any(r["arm"] == k for r in git)
    }
    rates = {k: collections.Counter() for k in E.ACTIONS}
    for g in groups:
        for mode in E.ACTIONS:
            c = E.proposal(g, mode)
            bucket = ("admit" if c["gate"] else "reject") + ("_pass" if c["valid"] else "_fail")
            rates[mode][bucket] += 1
    patterns = {}
    for treatment in E.ACTIONS:
        counts = collections.Counter()
        for g in groups:
            c = E.proposal(g, treatment)
            label = (
                int(bool(c["legacy"])),
                int(bool(c["feature"])),
                int(bool(c["audit_legacy"])),
                int(bool(c["audit_feature"])),
            )
            counts["".join(map(str, label))] += 1
        patterns[treatment] = counts
    transitions = {}
    for mode in T.MODES:
        d = collections.Counter()
        for g in groups:
            if len(g["proposals"]) == 1:
                continue
            base, revised = (E.proposal(g, x) for x in ("initial", mode))
            d[("pass" if base["valid"] else "fail") + "_to_" + ("pass" if revised["valid"] else "fail")] += 1
        transitions[mode] = d
    probes = collections.Counter()
    for t in T.TASKS:
        probes.update({k: len(v) for k, v in T.suites(t).items()})
    return dict(
        files=len(T.PINS),
        tasks=len(T.TASKS),
        trials=len(groups),
        probes=probes,
        costs=costs(groups),
        arms=summarize_groups(groups),
        by_project=per_project,
        by_kind=families,
        by_rule=by_rule,
        contrasts=contrasts(per_project),
        transitions=transitions,
        git=timing(git),
        receipts=paired,
        controls=controls,
        paired_decisions=rates,
        patterns=patterns,
        inputs={f.name: T.digest(f.read_bytes()) for f in sorted(E.DATA.glob("*20261214.jsonl"))},
    )


if __name__ == "__main__":
    print(json.dumps(results(), indent=2, sort_keys=True))
