"""Verify the complete M20 schedule and reconstruct scored proposals from redacted responses."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = load(HERE / "measure.py")
T = M.T
ACTIONS = ("initial",) + T.MODES
ARMS = {
    "A": ("initial", "open"),
    "B": ("examples", "open"),
    "C": ("initial", "legacy"),
    "D": ("examples", "both"),
    "E": ("initial", "both"),
    "F": ("examples", "legacy"),
}


def read(path):
    return [json.loads(s) for s in path.read_text().splitlines()]


def label(task, repeat):
    return f"{task}-{repeat}"


def validate_row(row, identity, prior, meta):
    assert row["status"] == "ok" and row["unchanged"] and not row["tool_events"] and not row["exit"]
    task, repeat, mode = identity
    assert (row["task"], row["repeat"], row["treatment"]) == identity
    assert meta["client"] == row["client"] and meta["requested"] == row["requested"]
    msg = T.request(task, mode, prior)
    assert row["prompt_digest"] == T.digest(msg.encode())
    assert row["seconds"] >= 0 and row["usage"]["output_tokens"] > 0
    assert all(type(v) is int and v >= 0 for v in row["usage"].values())
    if row["answer"]:
        assert T.digest(row["answer"].encode()) == row["response_digest"]
        T.expression(row["answer"], T.split(task)[0])
    else:
        assert len(row["response_digest"]) == 64
    return T.assess(task, row["answer"])


def candidate(row, errors):
    g1, g2, h1, h2 = [len(errors[k]) for k in T.SUITES]
    u = row["usage"]
    return dict(
        text=row["answer"],
        action=row["treatment"],
        legacy=g1,
        feature=g2,
        audit_legacy=h1,
        audit_feature=h2,
        valid=not (h1 or h2),
        gate=not (g1 or g2),
        seconds=row["seconds"],
        input=u["input_tokens"],
        output=u["output_tokens"],
        cached=u.get("cached_input_tokens", 0),
        reasoning=u.get("reasoning_output_tokens", 0),
    )


def groups(phase, data=DATA):
    path = data / (phase + "-20261214.jsonl")
    meta = json.loads((data / (phase + "-meta-20261214.json")).read_text())
    assert meta["phase"] == phase and meta["seed"] == M.SEED
    assert meta["requested"] == M.MODELS[meta["client"]]
    assert (phase == "test") == bool(meta["lock"])
    rows = iter(read(path))
    result = []
    for task, repeat, order in M.schedule(phase):
        p, kind, rule = T.split(task)
        split = next(k for k, names in M.SPLIT.items() if p in names)
        candidates = {}
        for mode in ["initial"] + order:
            if candidates and candidates["initial"]["gate"]:
                break
            row = next(rows)
            err = validate_row(row, (task, repeat, mode), candidates.get("initial", {}).get("text"), meta)
            candidates[mode] = candidate(row, err)
        base = candidates["initial"]
        failures = base["legacy"] + base["feature"]
        cell = 2 * T.KINDS.index(kind) + int(failures > 2)
        result.append(
            dict(
                key=label(task, repeat),
                project=p,
                task=task,
                split=split,
                repeat=repeat,
                rule=rule,
                cell=cell,
                proposals=candidates,
            )
        )
    assert next(rows, None) is None
    assert len(set(g["key"] for g in result)) == len(result)
    return result


def proposal(group, mode):
    if mode not in ACTIONS:
        raise KeyError(mode)
    d = group["proposals"]
    return d["initial"] if d["initial"]["gate"] else d[mode]


def outcome(group, mode, gate="both"):
    c = proposal(group, mode)
    initial = group["proposals"]["initial"]
    repair = c["action"] != "initial"
    accepted = {"open": True, "legacy": c["legacy"] == 0, "both": c["gate"]}[gate]
    valid = c["valid"]
    return dict(
        admitted=int(accepted),
        useful=int(accepted and valid),
        violation=int(accepted and not valid),
        rejected_valid=int(not accepted and valid),
        union_rejection=int(not accepted and valid and c["gate"]),
        audit_pass=int(valid),
        legacy_miss=int(bool(c["audit_legacy"])),
        feature_miss=int(bool(c["audit_feature"])),
        guard_pass=int(c["gate"]),
        repair=int(repair),
        calls=1 + int(repair),
        **{
            k: initial[k] + (c[k] if repair else 0)
            for k in ("input", "output", "cached", "reasoning", "seconds")
        },
    )
