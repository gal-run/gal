"""Blind case evaluation of fully collected slates. No calls or network requests during scoring."""
from __future__ import annotations

import concurrent.futures
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("collect", HERE / "collect.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
B, T, F = C.B, C.T, C.F
ACTIONS = ("start",) + T.ARMS
PUBLIC = {"client", "requested", "arm", "index", "started", "prompt_digest", "response_digest",
          "usage", "exit", "tool_events", "seconds", "unchanged", "status"}


def validate_response(row, raw, t, arm, index, origin, client, before, groups):
    assert raw["task"] == row["task"] == t["task"]
    assert (raw["arm"], raw["index"], raw["status"]) == (arm, index, "ok")
    assert F.sha(raw["answer"].encode()) == raw["response_digest"]
    if raw["client"] == "archive":
        assert arm == "start" and origin != "live" and raw["requested"] == origin
        assert raw["response_digest"] == row["archives"][origin]["proposal"]
        assert raw["usage"] is None and raw["prompt_digest"] is None
    else:
        assert raw["client"] == client and raw["requested"] == C.E.MODELS[client]
        assert raw["tool_events"] == 0 and raw["exit"] == 0 and raw["unchanged"] is True
        assert origin == "live" or arm != "start"
        prompt = C.context(t, groups, arm, before)
        assert raw["prompt_digest"] == F.sha(prompt.encode())
        assert raw["usage"]["output_tokens"] > 0


def one(cache, rt, directory, row, schedule, start, phase, origin, client):
    r, t, groups = C.materialize(cache, row)
    records = []
    for i in range(start, start+4):
        base = directory / f"{i:04d}"
        item = T.load(base / "record.json")
        reply = T.load(base / "reply.json")
        assert all(item[k] == v for k, v in reply.items())
        assert schedule[i][0] == row["task"]
        validate_response(row, item, t, schedule[i][1], i, origin, client,
                          None if not records else records[0], groups)
        records.append(item)
    arms, memo = {}, {}
    initial = None
    for raw in records:
        arm = raw["arm"]
        cand = T.candidate(raw["answer"], t, initial)
        fields = {k:v for k,v in cand.items() if k != "patch"}
        if arm == "start":
            assert raw["candidate"] == fields
            initial = cand
        cache_key = cand["binding"] or cand["code"]
        reuse = cache_key in memo
        if reuse:
            checks = memo[cache_key]
        else:
            checks = dict(raw.get("checks", {}))
            for stage, group in groups.items():
                if stage not in checks:
                    checks[stage], _ = T.grade(r, cache, rt, group, cand)
            memo[cache_key] = checks
        assert all(T.allows(cand, group, checks[stage]) == checks[stage]["admitted"]
                   for stage, group in groups.items())
        meta = {k:v for k,v in raw.items() if k in PUBLIC}
        arms[arm] = dict(meta, candidate=fields, checks=checks, reused=reuse)
    assert set(arms) == set(ACTIONS)
    return dict(task=row["task"], repo=row["repo"], phase=phase, origin=origin, client=client,
                context_chars=len(t["context"]), issue_chars=len(t["issue"]), modules=row["modules"], arms=arms)


def run(cache, rt, root, client, phase, origin, lo, hi, workers):
    manifest = T.load(B.MANIFEST)
    rows = {x["task"]: x for x in B.sample(manifest, phase, origin)}
    schedule = list(B.schedule(manifest, phase, origin))
    directory = root / client / (phase + "-" + origin)
    meta = T.load(directory / "meta.json")
    assert meta["schedule"] == T.digest(schedule)
    assert meta["frame"] == F.sha(B.MANIFEST.read_bytes())
    if phase == "transfer":
        assert meta["lock"] == F.sha(C.LOCK.read_bytes())
    out = directory / "scored"
    def entry(j):
        name = schedule[j*4][0]
        dest = out / (name + ".json")
        if not dest.exists():
            result = one(cache, rt, directory, rows[name], schedule, j*4, phase, origin, client)
            T.write(dest.with_suffix(".tmp"), result)
            dest.with_suffix(".tmp").replace(dest)
        return name
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for k in pool.map(entry, range(lo, min(hi, len(rows)))):
            print(k, "evaluated", flush=True)


if __name__ == "__main__":
    run(*(Path(x).resolve() for x in sys.argv[1:4]), *sys.argv[4:7], *map(int,sys.argv[7:10]))
