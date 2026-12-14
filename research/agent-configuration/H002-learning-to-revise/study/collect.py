"""Opt-in fixed-response collection. One client at a time. No agent use outside the benchmark."""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("frame", HERE / "frame.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
H, T, F = B.H, B.T, B.F
prior = HERE.parents[1] / "E008-preserving-the-requested-change/study/measure.py"
e = importlib.util.spec_from_file_location("measure", prior)
E = importlib.util.module_from_spec(e)
e.loader.exec_module(E)
LOCK = T.DATA / "frozen-20261214.json"


def wire(client, proc):
    # Reuse E008's client, tool, quota and usage checks. The answer language here is an edit array.
    # Only replace E008's arithmetic validator inside the private module object. T.candidate checks content.
    saved = E.T.expression
    try:
        E.T.expression = lambda text, unused: None
        record = E.parse(client, proc, None)
    finally:
        E.T.expression = saved
    if record["status"] == "ok":
        usage = record["usage"]
        if (not usage or usage.get("output_tokens", 0) < 1 or any(v < 0 for v in usage.values())
                or F.sha(record["answer"].encode()) != record["response_digest"]):
            record["status"] = "client_error"
    return record


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def write(path, value):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as out:
        print(T.canonical(value), file=out)
        out.flush()
        os.fsync(out.fileno())


def invoke(t, prompt, client, worklog):
    rec = dict(started=now(), prompt_digest=F.sha(prompt.encode()), client=client, requested=E.MODELS[client])
    with tempfile.TemporaryDirectory(prefix="fixed-issue-", dir="/tmp") as tmp:
        work = Path(tmp)
        for name, lines in t["modules"].values():
            path = work / T.R.P.relative(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("".join(lines))
        (work / "AGENTS.md").write_text(T.RULE + "\n")
        subprocess.run(["git", "-c", "init.templateDir=", "init", "-q"], cwd=work, env=E.ENV, check=True)
        before = E.snapshot(work)
        stamp = time.monotonic()
        write(worklog / "before.json", dict(location=tmp, snapshot=before, request=rec))
        try:
            result = subprocess.run(E.command(client), cwd=work, env=E.ENV, input=prompt, text=True,
                                    capture_output=True, timeout=150)
            rec.update(wire(client, result))
        except subprocess.TimeoutExpired:
            rec["status"] = "timeout"
        rec.update(seconds=round(time.monotonic()-stamp, 3), unchanged=E.snapshot(work) == before)
        if not rec["unchanged"]:
            rec["status"] = "isolation"
        write(worklog / "reply.json", rec)
    return rec


def setup(cache, phase, origin, client, root):
    manifest = T.load(B.MANIFEST)
    schedule = list(B.schedule(manifest, phase, origin))
    if not schedule:
        raise ValueError("empty phase")
    frozen = None
    if phase == "transfer":
        if not LOCK.is_file():
            raise ValueError("freeze fitted policies before transfer")
        frozen = F.sha(LOCK.read_bytes())
        if T.load(LOCK)["frame"] != F.sha(B.MANIFEST.read_bytes()):
            raise ValueError("foreign lock")
    if origin != "live" and client != "codex":
        raise ValueError("archive reviewer")
    directory = root / client / (phase + "-" + origin)
    config = dict(client=client, requested=E.MODELS[client], phase=phase, origin=origin, lock=frozen,
                  frame=F.sha(B.MANIFEST.read_bytes()), schedule=T.digest(schedule),
                  collector=F.sha(Path(__file__).read_bytes()), task_spec=F.sha((HERE / "tasks.py").read_bytes()),
                  command=T.digest(E.command(client)), python=platform.python_version())
    if not (directory / "meta.json").exists():
        version = subprocess.check_output([client, "--version"], env=E.ENV, text=True, timeout=15).strip()
        write(directory / "meta.json", dict(config, version=version, created=now()))
    meta = T.load(directory / "meta.json")
    if any(meta[k] != v for k, v in config.items()):
        raise ValueError("configuration changed")
    if (root / client / "STOP").exists():
        raise ValueError("prior client stop")
    return directory, {x["task"]: x for x in B.sample(manifest, phase, origin)}, schedule


def materialize(cache, row):
    r = F.frame(cache)[row["task"]]
    assert r["base_commit"] == row["base_commit"]
    T.R.P.build(r, cache, row["archive_sha256"])
    t = T.build(r, cache)
    if row["start"] != F.sha(T.request(t, "start").encode()):
        raise ValueError("prompt drift")
    groups = T.parts(r, row, cache)
    assert all(T.digest(g) == row["tests"][k]["digest"] for k, g in groups.items())
    return r, t, groups


def context(t, groups, arm, start=None):
    if arm == "start":
        return T.request(t, "start")
    shown = {}
    # Compare complete case IDs. Some Django and pytest names are prefixes of other case names.
    withheld = set(groups["audit"][0] + groups["audit"][1])
    for stage in (("gate", "probe") if arm == "probe" else ("gate",) if arm == "gate" else ()):
        report = start["feedback"][stage]
        visible = groups[stage][0] + groups[stage][1]
        if "invalid" not in report:
            if [x["test"] for x in report["tests"]] != visible or withheld.intersection(visible):
                raise ValueError("foreign observations")
            for obs in report["tests"]:
                if "detail" in obs:
                    reason = T.scrub(obs["detail"])
                    for hidden in sorted(withheld, key=len, reverse=True):
                        reason = reason.replace(hidden, "<withheld>")
                    obs["detail"] = reason
        shown[stage] = report
    return T.request(t, arm, start["answer"], shown)


def assessment(t, r, groups, cache, rt, record, previous=None):
    prior_candidate = T.candidate(previous["answer"], t) if previous else None
    decision = T.candidate(record["answer"], t, prior_candidate)
    info = {k: v for k, v in decision.items() if k != "patch"}
    checks, feedback = {}, {}
    for k in ("gate", "probe"):
        checks[k], feedback[k] = T.grade(r, cache, rt, groups[k], decision)
        assert T.allows(decision, groups[k], checks[k]) == checks[k]["admitted"]
    return dict(candidate=info, checks=checks, feedback=feedback)


def run(args):
    origin, phase, client = args.origin, args.phase, args.client
    cache, root, rt = args.cache.resolve(), args.out.resolve(), args.python_root.resolve()
    os.umask(0o077)
    folder, rows, todo = setup(cache, phase, origin, client, root)
    marker = root / client / "inflight"
    if marker.exists():
        raise ValueError("inspect interrupted request before any continuation")
    for i, (name, arm) in enumerate(todo):
        worklog = folder / f"{i:04d}"
        path = worklog / "record.json"
        if path.exists():
            prior_row = T.load(path)
            if prior_row["status"] != "ok" or (prior_row["task"], prior_row["arm"]) != (name, arm):
                raise ValueError("broken prefix")
            continue
        if worklog.exists() or (folder/f"{i+1:04d}").exists():
            raise ValueError("incomplete prefix")
        r, t, groups = materialize(cache, rows[name])
        start = None if arm == "start" else T.load(folder / f"{i-i%4:04d}" / "record.json")
        write(marker, dict(position=i, task=name, arm=arm, phase=phase, origin=origin, time=now()))
        worklog.mkdir()
        if arm == "start" and origin != "live":
            raw = H.archive(origin, cache).get(name, "")
            info, answer = H.qualify(raw, t)
            assert info == rows[name]["archives"][origin] and answer
            rec = dict(client="archive", requested=origin, response_digest=info["proposal"],
                       answer=answer, status="ok", exit=None, seconds=None, tool_events=None,
                       usage=None, unchanged=None, prompt_digest=None)
            write(worklog / "reply.json", rec)
        else:
            prompt = context(t, groups, arm, start)
            rec = invoke(t, prompt, client, worklog)
        rec.update(task=name, arm=arm, index=i)
        if rec["status"] != "ok":
            write(root / client / "STOP", dict(position=i, task=name, status=rec["status"], time=now()))
            raise SystemExit("stopped on " + rec["status"])
        # Store the initial check reports before scheduling any continuation. No audit is run here.
        # Second proposals are tested later, in a separate, offline scoring pass.
        if arm == "start":
            rec.update(assessment(t, r, groups, cache, rt, rec))
        write(path, rec)
        marker.unlink()
        print(phase, origin, i+1, len(todo), name, arm, rec["status"], rec["seconds"], flush=True)
        if args.one:
            return
    print("complete", phase, origin, len(todo), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("client", choices=list(E.MODELS))
    cli.add_argument("phase", choices=sorted(set(B.PHASE.values())))
    cli.add_argument("origin", choices=["live", *H.SOURCES])
    cli.add_argument("cache", type=Path)
    cli.add_argument("python_root", type=Path)
    cli.add_argument("out", type=Path)
    cli.add_argument("--one", action="store_true")
    cli.add_argument("--live", action="store_true", required=True)
    run(cli.parse_args())
