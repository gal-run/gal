"""M24 explores vocabulary sensitivity after observing one attrs miss in fit. Never used for search."""

from __future__ import annotations

from collections import Counter
import importlib.util
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fixtures", HERE / "tests.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
E = F.E
T = F.T


def generated(task):
    left, right, _, key, _ = T.criteria(task)

    def tagged(s):
        return left + s + right

    atoms = ["m", "MiX", "33", "é", "ß", "漢", "İ", "a/B", "x  y", "[z]", "@m", "q!", "old/t", r"a\"b"]
    affixes = ["", "_", "__", " ", "  ", "/", "\\", ".", "-", "@", "!", '"', "[]"]
    payload = {u + v for u in affixes for v in atoms} | {v + u for u in affixes for v in atoms}
    payload.update(affixes)
    for chars in product(*[(c, c.upper()) for c in key]):
        name = "".join(chars)
        payload.update(name + suffix for suffix in ("", "/", "/A", "/sub/q", ".y", "0", "_k"))
    all_values = set()
    for s in payload:
        all_values.update((s, tagged(s), tagged(tagged(s)), "p" + tagged(s) + "s"))
    seen = {x for cases in T.suites(task).values() for x, _ in cases}
    return sorted(all_values - seen - {""}, key=lambda x: (len(x), x))


def error(task, text, inputs):
    project = T.split(task)[0]
    try:
        tree = T.expression(text, project)
    except (SyntaxError, ValueError, TypeError, RecursionError):
        tree = None
    for x in inputs:
        kind, y = F.oracle(task, x)
        actual = None
        if tree is not None:
            try:
                actual = T.interpret(tree, project, x)
            except (TypeError, IndexError, ValueError, KeyError, OverflowError, RecursionError):
                pass
        if actual != y:
            return dict(kind=kind, input=x, expected=y, actual=actual)
    return None


def inspect():
    probes = {t: generated(t) for t in T.TASKS}
    for task, values in probes.items():
        assert error(task, T.gold(task), values) is None
        assert not set(values) & {x for pairs in T.suites(task).values() for x, _ in pairs}
    sizes = {t: len(v) for t, v in probes.items()}
    return probes, sizes


def results():
    probes, sizes = inspect()
    summaries = {k: {a: Counter() for a in E.ARMS} for k in ["fit", "test", "all"]}
    failures = []
    by_repo = {p: Counter() for p in T.PINS}
    for phase in ("fit", "test"):
        for g in E.groups(phase):
            errors = {
                a: error(g["task"], row["text"], probes[g["task"]]) for a, row in g["proposals"].items()
            }
            for arm, (mode, gate) in E.ARMS.items():
                c = E.proposal(g, mode)
                passed = E.outcome(g, mode, gate)["admitted"]
                union = c["valid"] and c["gate"]
                miss = errors[c["action"]]
                values = dict(
                    n=1,
                    admitted=passed,
                    valid=int(passed and c["valid"]),
                    union=int(passed and union),
                    expanded=int(passed and union and miss is None),
                    new_failure=int(passed and union and miss is not None),
                )
                for k in (phase, "all"):
                    summaries[k][arm].update(values)
                if arm == "D":
                    by_repo[g["project"]].update(values)
            for a, c in g["proposals"].items():
                if c["valid"] and c["gate"] and errors[a]:
                    failures.append(dict(key=g["key"], phase=phase, action=a, **errors[a]))
    return dict(
        counts=sizes,
        total=sum(sizes.values()),
        summaries=summaries,
        by_project=by_repo,
        counterexamples=failures,
    )


if __name__ == "__main__":
    print(json.dumps(results(), indent=2, sort_keys=True))
