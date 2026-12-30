"""Observe the TypeScript fixtures, measure collisions, and compare actual rules."""
import argparse
import itertools
import json
import subprocess
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
REPORT = DATA / "placement-20261230.json"
POLICIES = ("joint", "write")
LABELS = ("AA", "AM", "MA", "MM") * 3
YES = "flag"
NO = "clear"
UNKNOWN = "defer"


def assess(policy, write, conflict, *, mutant=False):
    required = [write] if policy == "write" else [write, conflict]
    if "M" in required:
        return YES
    if "?" in required and not mutant:
        return UNKNOWN
    return NO


def check_model(mutant):
    spec = (DATA / "decisions-20261230.txt").read_text().splitlines()
    answers = {}
    for row in spec:
        tag, policy, w, c, value = row.split()
        assert tag == "case"
        answers[policy, w, c] = value
    assert len(spec) == len(answers) == 18
    assert set(answers) == set(itertools.product(POLICIES, "AM?", "AM?"))
    # Test the observed boundary before the rest of the generated truth table.
    assert assess("joint", "A", "?", mutant=mutant) == answers["joint", "A", "?"] == UNKNOWN, (
        "unseen conflict was silently cleared")
    for (criterion, w, c), expected in answers.items():
        assert assess(criterion, w, c, mutant=mutant) == expected
        possible = {answers[criterion, a, b] for a, b in itertools.product("AM", repeat=2)
                    if w in ("?", a) and c in ("?", b)}
        assert possible == ({YES, NO} if expected == UNKNOWN else {expected})
    return answers


def verify_execution(runs, label):
    cancelled = {"status": "cancelled", "version": 2}
    old = {"status": "cancelled", "version": 1}
    expected = {
        "save": (cancelled, cancelled, 1),
        "stale": ("conflict", {"status": "booked", "version": 2}, 1),
        "gone": ("missing", None, 1),
        "repeat": (old, old, 0),
    }
    assert set(runs) == set(expected)
    for name, (response, booking, attempts) in expected.items():
        got = runs[name]
        assert got["public"] == dict(response=response, row=booking, attempts=attempts)
        assert got["write"] == (label[0] if attempts else "?")
        assert got["conflict"] == (label[1] if name == "stale" else "?")


def inspect_source(files, policy, method):
    # Explicit baselines for the three authored syntactic forms only.
    text = files["model"]
    translated = policy == "joint" and "throw new Error('conflict')" in text
    initiated = "repo.cancelIfUnchanged(" in text
    if "return step(row)" in text:
        if method == "ban_callbacks":
            initiated = True
        if method == "follow_binding":
            wiring = files["binding"] or files["application"]
            assert ("const step = persist;" in wiring) != ("const step = identity;" in wiring)
            initiated = "const step = persist;" in wiring
    return YES if initiated or translated else NO


def procedures(row, criterion):
    obs = row["runs"]
    values = {k: inspect_source(row["files"], criterion, k)
              for k in ("model_literal", "ban_callbacks", "follow_binding")}
    values["save_trace"] = assess(criterion, obs["save"]["write"], obs["save"]["conflict"])
    values["both_traces"] = assess(criterion, obs["save"]["write"], obs["stale"]["conflict"])
    return values


def observations(row):
    files = row["files"]
    return {
        "external": [v["public"] for v in row["runs"].values()],
        "model": files["model"],
        "model_application": [files["model"], files["application"]],
        "all_files": files,
        "save_trace": [row["runs"]["save"]["write"], row["runs"]["save"]["conflict"]],
        "both_traces": [row["runs"]["save"]["write"], row["runs"]["stale"]["conflict"]],
    }


def bound(rows):
    groups = defaultdict(list)
    for observation, answer, case in rows:
        groups[json.dumps(observation, sort_keys=True)].append((answer, case))
    mistakes, covered, mixed = 0, 0, []
    for pairs in groups.values():
        clean = sum(a == NO for a, _ in pairs)
        bad = len(pairs) - clean
        assert all(a in (NO, YES) for a, _ in pairs)
        mistakes += min(clean, bad)
        if bad and clean:
            mixed.append([case for _, case in pairs])
        else:
            covered += len(pairs)
    return dict(groups=len(groups), min_errors=mistakes, answerable=covered, mixed=mixed)


def scores(rows, criterion, method):
    counts = {k: 0 for k in ["true_flag", "false_flag", "miss", "clean", "defer_bad", "defer_clean"]}
    for row in rows:
        actual = row["truth"][criterion]
        decided = row["prediction"][criterion][method]
        names = {YES: ("false_flag", "true_flag"), NO: ("clean", "miss"),
                 UNKNOWN: ("defer_clean", "defer_bad")}
        counts[names[decided][actual == YES]] += 1
    counts["answered"] = len(rows) - counts["defer_bad"] - counts["defer_clean"]
    return counts


def study(mutant):
    oracle = check_model(mutant)
    rows = json.loads(subprocess.check_output(["node", str(HERE / "cancellation.mjs")]))
    assert [r["style"] for r in rows] == [k for k in ("direct", "inline", "bound") for _ in range(4)]
    for row, label in zip(rows, LABELS, strict=True):
        verify_execution(row["runs"], label)
        row["id"] = row["style"] + "-" + label
        row["truth"] = {p: oracle[p, *label] for p in POLICIES}
        row["prediction"] = {p: procedures(row, p) for p in POLICIES}
        assert row["truth"]["joint"] == (NO if label == "AA" else YES)
        assert row["truth"]["write"] == (YES if label in ("MA", "MM") else NO)
        for p in POLICIES:
            assert row["prediction"][p]["both_traces"] == row["truth"][p]
            assert row["prediction"][p]["follow_binding"] == row["truth"][p]
    views = {}
    measured = {}
    for p in POLICIES:
        views[p] = {k: bound((observations(r)[k], r["truth"][p], r["id"]) for r in rows)
                    for k in observations(rows[0])}
        measured[p] = {k: scores(rows, p, k) for k in rows[0]["prediction"][p]}
    policies = {
        "without_rule": bound((r["files"], r["truth"][p], r["id"] + "-" + p)
                              for r in rows for p in POLICIES),
        "with_rule": bound(((r["files"], p), r["truth"][p], r["id"] + "-" + p)
                           for r in rows for p in POLICIES),
    }
    # These independent checks keep the collision witnesses and both errors visible.
    assert rows[8]["files"]["model"] == rows[10]["files"]["model"]
    assert rows[8]["files"]["application"] == rows[10]["files"]["application"]
    assert rows[8]["files"]["binding"] != rows[10]["files"]["binding"]
    assert [x["min_errors"] for x in views["joint"].values()] == [3, 2, 1, 0, 3, 0]
    assert [x["answerable"] for x in views["joint"].values()] == [0, 8, 10, 12, 6, 12]
    assert [x["min_errors"] for x in policies.values()] == [3, 0]
    assert measured["joint"]["model_literal"]["miss"] == 2
    assert measured["joint"]["ban_callbacks"]["false_flag"] == 2
    assert measured["joint"]["save_trace"]["defer_bad"] == 3
    assert measured["joint"]["save_trace"]["defer_clean"] == 3
    return dict(cases=rows, executions=sum(len(r["runs"]) for r in rows),
                views=views, policies=policies, procedures=measured)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--assume-clear", action="store_true", help="negative control")
    args = cli.parse_args()
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    result = study(args.assume_clear)
    encoded = json.dumps(result, sort_keys=True, indent=2) + "\n"
    if args.check:
        assert REPORT.read_text() == encoded, "recorded and fresh observations differ"
        print("All executable cases match the recorded observations and Lean decisions.")
    else:
        print(encoded, end="")
