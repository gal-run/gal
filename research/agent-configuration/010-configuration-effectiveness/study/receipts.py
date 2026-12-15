"""Pack or verify sanitized controls and paired trial receipts. No provider access."""
from collections import Counter
from datetime import datetime
import importlib.metadata
import json
import math
from pathlib import Path
import re
import stat
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design as D
import evaluate as E
import stopping as S

MANIFEST = D.LOCK
LOCK = D.sha(MANIFEST.read_bytes())
CONTROLS = D.DATA/"calibration-20261215.jsonl"
TABLES = [D.DATA/f"issues-{x}-20261215.jsonl" for x in ("a", "b")]
RUNTIME = D.DATA/"runtime-20261215.json"
VISIBILITY = D.DATA/"visibility-20261215.jsonl"
STAGES = ("first", "second")
USAGE = ("input_tokens", "cached_input_tokens", "cache_write_input_tokens", "output_tokens",
         "reasoning_output_tokens")
TYPES = {"valid", "empty", "syntax", "scope", "size", "encoding", "test_interference", "json",
         "format", "overlap", "unchanged"}
OUTCOMES = {"passed", "failed", "error", "skipped", "missing"}
MODEL_BIN = "3a06dba71debee8e224a2456767df20081b94478eae5341af05a8ba5f132885f"


def digest(x):
    return isinstance(x, str) and bool(re.fullmatch(r"[0-9a-f]{64}", x))


def read(path):
    return list(map(json.loads, path.read_text().splitlines()))


def write(path, records):
    with path.open("x") as f:
        for r in records:
            print(D.canonical(r), file=f)


def design():
    m = D.load(MANIFEST)
    assert m["design"] == D.sha(Path(D.__file__).read_bytes())
    assert m["upstream"] == D.sha(D.FRAME.read_bytes())
    assert m["model"] == D.MODEL and m["client"] == D.VERSION
    planned = {}
    for spec, (row, key, first, order) in zip(m["rows"], D.ordered(), strict=True):
        assert spec["task"] == row["task"] and spec["repo"] == row["repo"]
        assert spec["modules"] == row["modules"] and spec["base"] == row["base_commit"]
        assert spec["order"] == order and spec["target"] == key and spec["first"] == D.KEYS[first]
        assert spec["counts"] == [sum(block["counts"][i] for block in row["tests"].values()) for i in (0, 1)]
        assert spec["depth"] > 0 and set(spec["files"]) == set(order)
        assert all(digest(s) for s in (spec["prompt"], spec["checks"], *spec["files"].values()))
        assert spec["files"]["rule"] == spec["files"]["replica"]
        for arm in set(order)-{"nested", "reverse"}:
            assert D.digest(D.locations(Path("fixture"), arm, key)) == spec["files"][arm]
        for arm in order:
            planned[len(planned)] = (spec, arm)
    assert len(planned) == 824
    return m, planned


def visibility():
    table = {}
    for row in read(VISIBILITY):
        label = row["key"], row["arm"]
        assert label in [(key, arm) for key in D.KEYS for arm in D.ARMS]
        assert row["repetition"] in (0, 1)
        pair = table.setdefault(label, {})
        assert row["repetition"] not in pair
        pair[row["repetition"]] = {k: row[k] for k in ("instructions", "skill_name", "checklist")}
    assert len(table) == 24
    for (key, arm), pair in table.items():
        opposite = next(k for k in D.KEYS if k != key)
        assert pair[0] == pair[1]
        expected = {"blank": [], "note": [], "skill": [], "combined": [opposite],
                    "stale": [opposite], "nested": [opposite, key], "reverse": [key, opposite]}.get(arm, [key])
        assert pair[0]["instructions"] == [[k, "user"] for k in expected]
        assert pair[0]["skill_name"] == (arm in {"skill", "combined"})
        assert pair[0]["checklist"] == (arm == "review")
    return len(table)*2


def timed(record):
    t = record["seconds"]
    assert type(t) in (float, int) and math.isfinite(t) and t >= 0
    assert t == round(t, 3)
    return round(1000*t)


def qualify(check, spec):
    n, r = spec["counts"]
    assert set(check) == {"base", "gold"}
    for v in check.values():
        assert set(v) == {"outcomes", "exit", "complete", "seconds"}
        timed(v)
        assert type(v["complete"]) is bool and type(v["exit"]) is int
        assert len(v["outcomes"]) == n+r and set(v["outcomes"]) <= OUTCOMES
    base, gold = check["base"], check["gold"]
    return (base["complete"] and gold["complete"] and base["exit"] == 1 and gold["exit"] == 0
            and all(t in ("failed", "error") for t in base["outcomes"][:n])
            and base["outcomes"][n:] == ["passed"]*r and gold["outcomes"] == ["passed"]*(n+r))


def validate_trial(t, spec, arm, index):
    assert set(t) == set(E.PUBLIC) | {"candidate", "convention", "test", "repeat"}
    assert t["index"] == index and t["task"] == spec["task"] and t["arm"] == arm
    assert t["prompt"] == spec["prompt"] and t["layout"] == spec["files"][arm]
    assert t["version"] == D.VERSION and t["requested"] == D.MODEL and t["effort"] == "medium"
    assert t["client"] == "codex" and t["status"] == "ok" and t["unchanged"] is True
    assert type(t["exit"]) is int and type(t["tool_events"]) is int and t["exit"] == t["tool_events"] == 0
    assert datetime.fromisoformat(t["started"]).utcoffset().total_seconds() == 0 and timed(t) > 0
    assert digest(t["response_digest"]) and t["convention"] in D.KEYS + (None,)
    assert set(t["usage"]) == set(USAGE)
    u = t["usage"]
    assert all(type(x) is int and x >= 0 for x in u.values())
    assert u["input_tokens"] >= u["cached_input_tokens"] and u["output_tokens"] >= u["reasoning_output_tokens"]
    c = t["candidate"]
    assert set(c) == set(E.FIELDS) and c["code"] in TYPES
    assert all(type(c[k]) is int and c[k] >= 0 for k in ("count", "files", "added", "removed"))
    if c["code"] == "valid":
        assert t["convention"] is not None and digest(c["binding"])
        assert 0 < c["count"] <= 24 and 0 < c["files"] <= spec["modules"]
        assert 1 <= c["removed"] <= 420 and c["added"]+c["removed"] <= 420
    else:
        assert c["binding"] is None and not any(c[k] for k in ("count", "files", "added", "removed"))
    for run in ("test", "repeat"):
        validate_test(t[run], c, spec)


def validate_test(test, candidate, spec):
    assert test["checks"] == spec["checks"] and test["binding"] == candidate["binding"]
    assert [test["feature"], test["regression"]] == spec["counts"]
    assert type(test["admitted"]) is bool
    keys = {"state", "seconds", "outcomes", "binding", "checks", "feature", "regression", "admitted"}
    values = test["outcomes"]
    duration = timed(test)
    if candidate["code"] != "valid":
        assert set(test) == keys and test["state"] == "invalid"
        assert values == [] and not test["admitted"] and duration == 0
        return
    assert set(test) == keys | {"exit"} and type(test["exit"]) is int
    assert set(values) <= OUTCOMES and len(values) == sum(spec["counts"]) > 0
    assert test["state"] in {"pass", "fail", "incomplete"}
    if test["state"] != "incomplete":
        assert test["exit"] in (0, 1) and "missing" not in values
        assert (test["exit"] == 0) == all(v in {"passed", "skipped"} for v in values)
    ok = test["state"] != "incomplete" and test["exit"] == 0 and set(values) == {"passed"}
    assert ok == test["admitted"] == (test["state"] == "pass")


def record(path, spec, stage, order=None):
    row = D.load(path/spec_path(spec))
    assert row["task"] == spec["task"] and row["campaign"] == LOCK
    assert row["group"] == spec["checks"] and row["stage"] == stage
    if stage != "controls":
        assert set(row["results"]) == set(spec["order"] if order is None else order)
    return row


def spec_path(spec):
    return spec["task"]+".json"


def evidence(root, spec, folder, t, msg, index, arm):
    raw = E.check_reply(root, index, spec, arm, folder, msg)
    snapshot = D.load(root/f"{index:04d}"/"before.json")["snapshot"]
    source = {name: "".join(lines) for name, lines in t["modules"].values()}
    layouts, _ = D.locations(folder, arm, spec["target"])
    expected = source | layouts
    assert all(x != "symlink" and x[1] == D.sha(body.encode()) and stat.S_ISREG(x[0])
               for name, body in expected.items() for x in (snapshot[name],))
    ordinary = {k for k, v in snapshot.items() if not k.startswith(".git/") and stat.S_ISREG(v[0])}
    assert ordinary == set(expected)
    key, edits = D.unwrap(raw["answer"])
    cand = E.C.T.candidate(edits, t)
    return {k: raw[k] for k in E.PUBLIC} | {
        "convention": key, "candidate": {k: cand[k] for k in E.FIELDS}}


def versions(path):
    return {re.sub(r"[-_.]+", "-", d.name.lower()): d.version
            for d in importlib.metadata.distributions(path=[str(path/"libs")])}


def pack(private, cache, old_cache, runtime, destination, preview=False):
    assert __debug__
    E.check_environment(cache, runtime)
    manifest, planned = design()
    assert D.freeze(cache) == manifest
    observed = S.orders(list(planned.values()), S.END)
    subject = D.load(private/"trials"/"source.json")
    assert subject["binary"] == MODEL_BIN and subject["campaign"] == LOCK
    old, new = versions(old_cache), versions(cache)
    env = dict(interpreter="3.10.22", qualified=len(new), legacy=len(old),
               lock_sha256=D.sha((D.H2/"study"/"dependencies.txt").read_bytes()),
               versions={name: [old.get(name), new.get(name)] for name in sorted(old.keys()|new.keys())
                         if old.get(name) != new.get(name)}, source=subject)
    trials, checks = [], []
    index = 0
    for spec, original in zip(manifest["rows"], D.ordered(), strict=True):
        task = spec["task"]
        legacy = private/"wrong-runtime"
        control = dict(task=task, group=spec["checks"], qualified=record(private/"controls", spec, "controls")["checks"],
                       preliminary=record(legacy/"controls", spec, "controls")["checks"], first={}, second={})
        assert qualify(control["qualified"], spec)
        qualify(control["preliminary"], spec)
        checks.append(control)
        order = observed[task]
        if not order:
            assert not any((private/s/spec_path(spec)).exists() for s in STAGES)
            index += len(spec["order"])
            continue
        complete = all((private/s/spec_path(spec)).exists() for s in STAGES)
        if not complete:
            assert preview
            index += len(spec["order"])
            continue
        build, _, t, _, msg, folder = D.build(*original, cache, E.C)
        assert build == spec
        pair = [record(private/s, spec, s, order)["results"] for s in STAGES]
        previous = {s: record(legacy/s, spec, s)["results"] for s in STAGES if (legacy/s/spec_path(spec)).exists()}
        for arm in order:
            assert planned[index] == (spec, arm)
            rec = evidence(private/"trials", spec, folder, t, msg, index, arm)
            for v in pair + list(previous.values()):
                assert {k: x for k, x in v[arm].items() if k != "test"} == rec
            row = dict(**rec, test=pair[0][arm]["test"], repeat=pair[1][arm]["test"])
            validate_trial(row, spec, arm, index)
            for s, prev in previous.items():
                validate_test(prev[arm]["test"], row["candidate"], spec)
                control[s][arm] = prev[arm]["test"]
            trials.append(row)
            index += 1
        index += len(spec["order"])-len(order)
    assert index == 824 and (preview or len(trials) == S.END)
    if not preview:
        assert S.verify(trials) == observed
        assert D.load(private/"trials"/"inflight.json") == D.load(S.PATH)["interruption"]["observed"]
        assert not (private/"trials"/"STOP").exists()
        attempt = private/"interruption-0754"/"continuation"
        failed = D.load(attempt/f"{S.END:04d}"/"reply.json")
        assert failed == D.load(S.PATH)["recovery"]
        assert D.load(attempt/"STOP") == {k: failed[k] for k in ("arm","campaign","index","task")} | {
            "reason": failed["status"]}
        assert len(list((private/"trials").glob("[0-9]*/reply.json"))) == len(trials)
    destination.mkdir(exist_ok=True, parents=True)
    write(destination/CONTROLS.name, checks)
    D.save(destination/RUNTIME.name, env)
    for j, path in enumerate(TABLES):
        write(destination/path.name, (r for r in trials if r["index"]//412 == j))
    print(len(trials), "raw responses and both executions bound to the schedule.", flush=True)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("private", "cache", "old_cache", "runtime", "destination"):
        p.add_argument(name, type=lambda x: Path(x).resolve())
    p.add_argument("--preview", action="store_true")
    args = p.parse_args()
    if args.preview and args.destination == D.DATA:
        p.error("use a separate directory for a preview")
    pack(**vars(args))
