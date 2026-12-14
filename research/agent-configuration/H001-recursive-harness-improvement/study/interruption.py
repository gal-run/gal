"""Verify the recorded checkpoint and repeat the comparisons without the interrupted opportunity."""

from __future__ import annotations
import importlib.util
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("evaluate", HERE / "evaluate.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
S = V.S
E = S.E
M = E.load(E.HERE / "resume.py")


def inspect():
    checkpoint = json.loads((E.DATA / "collection-20261214.json").read_text())
    b = (E.DATA / "test-20261214.jsonl").read_bytes().splitlines(keepends=True)
    prefix = b[: checkpoint["recorded"]]
    assert E.T.digest(b"".join(prefix)) == checkpoint["prefix_sha256"]
    meta = json.loads((E.DATA / "test-meta-20261214.json").read_text())
    remaining = M.remaining([json.loads(r) for r in prefix], meta)
    first = checkpoint["first_missing"]
    k = (first["task"], first["repeat"], first["treatment"])
    assert remaining[0][:3] == k
    assert M.remaining([json.loads(r) for r in b], meta) == []
    for state in ("quota", "isolation", "client_error"):
        try:
            M.remaining([json.loads(prefix[0]) | {"status": state}], meta)
        except ValueError:
            continue
        raise AssertionError("must never retry a recorded error")
    fit = E.groups("fit")
    test = [g for g in E.groups("test") if g["key"] != E.label(*k[:2])]
    assert len(test) == 39
    arms = {k: [E.outcome(g, *policy) for g in fit + test] for k, policy in E.ARMS.items()}
    delivery = {
        key: {name: sum(x[name] for x in obs) for name in ("useful", "violation", "rejected_valid")}
        for key, obs in arms.items()
    }
    locked = json.loads((S.DATA / "frozen-20261214.json").read_text())
    groups = {k: [row for row in locked["policies"] if row["strategy"] == k] for k in S.SEARCHES}
    groups["constant"] = [locked["choice"]]
    groups.update(json.loads((S.DATA / "controls-20261214.json").read_text())["selections"])
    shifts = json.loads((S.DATA / "edits-20261214.json").read_text())["policies"]
    for kind in ("true", "empty", "shifted"):
        groups["retained_" + kind] = [
            row for row in shifts if row["start"] == "retained" and row["history"] == kind
        ]
    observed = {k: V.collect(test, [r["table"] for r in rows]) for k, rows in groups.items()}
    weighted = {k: mean(m["repo_u5"].values()) for k, m in observed.items()}
    micro = {k: m["mean"]["u5"] for k, m in observed.items()}
    trace = E.read(S.DATA / "trace-20261214.jsonl")
    op = V.audit([r for r in fit if r["split"] == "train"], test, trace, locked["policies"])
    return dict(
        remaining_test=len(test),
        remaining_total=len(fit) + len(test),
        delivery=delivery,
        primary_by_repo=weighted["recursive"] - weighted["fixed"],
        primary_by_attempt=micro["recursive"] - micro["fixed"],
        macro_utility=weighted,
        micro_utility=micro,
        memory_by_repo=weighted["retained_true"] - weighted["retained_empty"],
        one_step_by_attempt=op["path"][-2]["effect"],
    )


if __name__ == "__main__":
    print(json.dumps(inspect(), indent=2, sort_keys=True))
