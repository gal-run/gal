"""Reconstruct the fixed tasks, run isolated tests and retain no code in the public rows."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.metadata
import json
import re
import subprocess
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design as D

PUBLIC = ("index", "task", "arm", "prompt", "layout", "response_digest", "started", "client",
          "version", "requested", "effort", "seconds", "usage", "exit", "unchanged", "status", "tool_events")
FIELDS = ("binding", "code", "count", "files", "added", "removed")
LOCK = D.sha(D.LOCK.read_bytes())
C = D.source()


def check_environment(cache, runtime):
    """Match the qualified interpreter and full installed set before selecting even cached results."""
    lock = (D.H2/"study"/"dependencies.txt").read_text()
    required = sorted(re.findall(r"^([a-zA-Z0-9_.-]+)==(\S+) ", lock, flags=re.MULTILINE))
    installed = sorted((re.sub(r"[-_.]+", "-", d.name).lower(), d.version)
                       for d in importlib.metadata.distributions(path=[str(cache/"libs")]))
    if not required or installed != required:
        raise ValueError("dependency set differs from the H002 runtime lock")
    version = subprocess.check_output([runtime/"bin/python3.10", "-ISB", "--version"], text=True)
    if version.strip() != "Python 3.10.22":
        raise ValueError("interpreter differs from the H002 runtime")


def cases(group):
    return group[0]+group[1]


def run_controls(r, group, cache, runtime):
    checks = {}
    for key in ("base", "gold"):
        run = C.T.R.execute(r, cache, runtime, cases(group), "gold" if key == "gold" else None)
        result = [run["outcomes"][x] for x in cases(group)]
        checks[key] = dict(outcomes=result, seconds=run["seconds"], exit=run["exit"], complete=run["complete"])
    # Record every control, including failures. The frozen comparisons are applied in analyze.py.
    # A failed calibration never becomes a passing result and never drops a task from the main frame.
    return checks


def check_reply(root, index, spec, arm, cwd, msg):
    work = root / f"{index:04d}"
    rec = D.load(work / "reply.json")
    prior = D.load(work / "before.json")
    marker = D.load(work / "started.json")
    assert rec["index"] == index and rec["arm"] == arm and rec["task"] == spec["task"]
    assert all(rec[k] == marker[k] for k in ("index", "task", "arm", "campaign"))
    assert rec["status"] == "ok" and rec["exit"] == rec["tool_events"] == 0 and rec["unchanged"] is True
    assert rec["campaign"] == LOCK and rec["prompt"] == D.sha(msg.encode()) == spec["prompt"]
    assert rec["layout"] == spec["files"][arm]
    assert rec["version"] == D.VERSION and rec["requested"] == D.MODEL and rec["effort"] == "medium"
    assert rec["response_digest"] == D.sha(rec["answer"].encode())
    expected, flags = D.locations(cwd, arm, spec["target"])
    assert all(prior["snapshot"][name][1] == D.sha(text.encode()) for name, text in expected.items())
    assert {x for x in prior["snapshot"] if x.endswith(".md")} == set(expected)
    cmd = C.E.command("codex")
    if flags:
        cmd[-1:-1] = ["-c", flags[0]]
    assert prior["args"] == cmd
    assert all(rec[k] == v for k, v in prior["request"].items())
    return rec


def evaluate(args, entry, spec, index):
    name = spec["task"]
    target = args.dest / f"{name}.json"
    order = spec["order"]
    if args.stage != "controls" and getattr(args, "recorded_prefix", False):
        import stopping
        assert D.load(stopping.PATH)["completed"] == stopping.END and LOCK == stopping.CAMPAIGN
        order = order[:max(0, stopping.END-index)]
    if target.exists():
        existing = D.load(target)
        assert existing["campaign"] == LOCK and existing["stage"] == args.stage
        if args.stage != "controls":
            assert set(existing["results"]) == set(order)
        return name, "exists"
    if args.stage != "controls" and (not order or not (
        args.private / f"{index + len(order) - 1:04d}" / "started.json").exists()):
        return name, "uncollected"
    check, r, t, group, prompt, cwd = D.build(*entry, args.cache, C)
    assert check == spec
    row = dict(task=name, campaign=LOCK, group=D.digest(group), stage=args.stage)
    if args.stage == "controls":
        row["checks"] = run_controls(r, group, args.cache, args.runtime)
    else:
        entries = list(enumerate(order, start=index))
        # Reverse trial order on the independent execution. Do not reuse equal patches.
        row["results"] = {}
        for pos, arm in (reversed(entries) if args.stage == "second" else entries):
            rec = check_reply(args.private, pos, spec, arm, cwd, prompt)
            key, edits = D.unwrap(rec["answer"])
            candidate = C.T.candidate(edits, t)
            result, _ = C.T.grade(r, args.cache, args.runtime, group, candidate)
            assert C.T.allows(candidate, group, result) == result["admitted"]
            info = {k: rec[k] for k in PUBLIC}
            info.update(convention=key, candidate={k: candidate[k] for k in FIELDS}, test=result)
            row["results"][arm] = info
    temporary = target.with_suffix(".writing")
    D.save(temporary, row)
    temporary.replace(target)
    return name, args.stage


def main(args):
    assert __debug__
    check_environment(args.cache, args.runtime)
    args.dest.mkdir(parents=True, exist_ok=True)
    if args.stage != "controls":
        assert D.load(args.private/"source.json")["campaign"] == LOCK
    index = 0
    jobs = []
    for entry, spec in zip(D.ordered(), D.load(D.LOCK)["rows"], strict=True):
        jobs.append((entry, spec, index))
        index += len(spec["order"])
    counts = {}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for task, state in pool.map(lambda v: evaluate(args, *v), jobs):
            counts[state] = counts.get(state, 0) + 1
            if state not in ("exists", "uncollected"):
                print(task, state, flush=True)
    print(counts, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("first", "second", "controls"))
    for name in ("cache", "runtime", "private", "dest"):
        p.add_argument(name, type=lambda x: Path(x).resolve())
    p.add_argument("--workers", default=3, type=int)
    p.add_argument("--recorded-prefix", action="store_true",
                   help="Score the observed part of the interrupted issue, leaving the frozen schedule intact.")
    main(p.parse_args())
