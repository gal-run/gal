"""M20 paired delivery to isolated, disposable Git repositories. No upstream operations."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
import os
import random
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("evidence", HERE / "evidence.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
H = E.load(HERE / "receiver.py")
T = E.T
ENV = {
    "PATH": os.environ["PATH"],
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_ALLOW_PROTOCOL": "file",
    "LANG": "C",
    "GIT_AUTHOR_NAME": "Measurement",
    "GIT_COMMITTER_NAME": "Measurement",
    "GIT_AUTHOR_EMAIL": "sample@example.invalid",
    "GIT_COMMITTER_EMAIL": "sample@example.invalid",
    "GIT_AUTHOR_DATE": "2001-01-01T00:00:00+0000",
    "GIT_COMMITTER_DATE": "2001-01-01T00:00:00+0000",
}


def git(where, *args, check=True):
    return subprocess.run(["git", *args], cwd=where, env=ENV, check=check, capture_output=True, timeout=30)


def push(task, gate, cache, file, *, rule=H.RULE, extra=False, wrong_pin=False, wrong_ref=False):
    filename = T.PINS[T.split(task)[0]]["path"]
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        src = d / "proposer"
        dst = d / "receiver.git"
        for path, opts in [(src, []), (dst, ["--bare"])]:
            git(d, "init", "--quiet", "--object-format=sha1", *opts, str(path))
        if gate != "open":
            trusted = d / "trusted.json"
            trusted.write_text(json.dumps(H.manifest(task, gate), sort_keys=True))
            pin = T.digest(trusted.read_bytes())
            if wrong_pin:
                trusted.write_bytes(b"{}")
            command = [
                sys.executable,
                "-I",
                "-B",
                str(HERE / "receiver.py"),
                str(trusted),
                pin,
                str(cache.resolve()),
            ]
            hook = dst / "hooks" / "pre-receive"
            hook.write_text("#!/bin/sh\nexec " + shlex.join(command) + "\n")
            hook.chmod(0o700)
        (src / filename).parent.mkdir(parents=True, exist_ok=True)
        (src / filename).write_bytes(file)
        (src / "AGENTS.md").write_bytes(rule)
        if extra:
            (src / "extra.txt").write_bytes(b"additional file\n")
        git(src, "add", "-f", "--", filename, "AGENTS.md", *(["extra.txt"] if extra else []))
        git(src, "commit", "--quiet", "-m", "candidate")
        oid = git(src, "rev-parse", "HEAD").stdout.decode().strip()
        ref = "refs/heads/another" if wrong_ref else H.RESULT
        start = time.perf_counter_ns()
        proc = git(src, "push", "--quiet", str(dst), "HEAD:" + ref, check=False)
        elapsed = round((time.perf_counter_ns() - start) / 1e6, 3)
        after = git(dst, "for-each-ref", "--format=%(refname) %(objectname)").stdout.decode().strip()
        assert after in ("", ref + " " + oid), after
        passed = bool(after)
        assert passed == (proc.returncode == 0)
        if passed:
            assert git(dst, "show", oid + ":" + filename).stdout == file
            assert git(dst, "show", oid + ":AGENTS.md").stdout == rule
        if gate == "open":
            assert passed
        else:
            receipt = "M20 unverified" if wrong_pin else "M20 " + oid + (" accept" if passed else " refuse")
            assert receipt.encode() in proc.stderr, proc.stderr[-300:]
        return dict(
            accepted=passed,
            commit=oid,
            after=oid if passed else None,
            module=T.digest(file),
            exit=proc.returncode,
            push_ms=elapsed,
        )


def plan(data):
    result = []
    for phase in ("fit", "test"):
        for group in E.groups(phase, data):
            for arm, (mode, gate) in E.ARMS.items():
                c = E.proposal(group, mode)
                result.append((group["key"], group["task"], arm, gate, c["action"], c["text"]))
            # Additional paired receipts for both remaining repair policies in M21.
            if not group["proposals"]["initial"]["gate"]:
                for mode in ("notice", "witness"):
                    c = E.proposal(group, mode)
                    result.append((group["key"], group["task"], "H-" + mode, "both", mode, c["text"]))
    for task in T.TASKS:
        revert = T.PINS[T.split(task)[0]]["before"]
        for gate in ("open", "legacy", "both"):
            for action, text in (("restore", revert), ("gold", T.gold(task))):
                result.append((task, task, "control-" + action, gate, action, text))
    random.Random(2026121408).shuffle(result)
    return result


def expected(task, gate, text):
    errors = T.assess(task, text)
    return gate == "open" or (not errors["legacy"] and (gate == "legacy" or not errors["feature"]))


def verify(row, item):
    key, task, arm, gate, action, text = item
    assert [row[k] for k in ("attempt", "task", "arm", "gate", "action")] == list(item[:5])
    assert row["expression"] == T.digest(text.encode())
    ok = expected(task, gate, text)
    assert row["accepted"] == ok == (row["exit"] == 0)
    assert row["after"] == (row["commit"] if ok else None)
    assert len(row["commit"]) == 40 and len(row["module"]) == 64
    assert 0 < row["push_ms"] < 30000
    if action in ("gold", "restore"):
        assert ok == (action == "gold" or gate != "both")


def audit(data=E.DATA, alternative=None):
    saved = E.read(data / "git-20261214.jsonl")
    identities = {}
    for row, item in zip(saved, plan(data), strict=True):
        verify(row, item)
        k = (row["task"], row["expression"])
        v = (row["commit"], row["module"])
        assert identities.setdefault(k, v) == v
    if alternative:
        for row, other in zip(saved, E.read(alternative), strict=True):
            assert row | {"push_ms": 0} == other | {"push_ms": 0}
    return saved


def receive(cache, item):
    key, task, arm, gate, action, text = item
    project = T.split(task)[0]
    # A redacted non-expression is represented by an invalid expression marker.
    file = T.patch(project, T.source(project, cache), text or "?")
    row = dict(attempt=key, task=task, arm=arm, gate=gate, action=action, expression=T.digest(text.encode()))
    row.update(push(task, gate, cache, file))
    verify(row, item)
    return row


def run(cache, data, out, workers=1):
    T.validate(cache)
    # Independent repositories. Ordered map retains the registered row order.
    with out.open("x") as f, ThreadPoolExecutor(max_workers=workers) as pool:
        for i, row in enumerate(pool.map(lambda item: receive(cache, item), plan(data)), 1):
            f.write(json.dumps(row, sort_keys=True) + "\n")
            if i % 100 == 0:
                f.flush()
                print(i, "verified pushes", flush=True)
    print(i, "receipts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--data", type=Path, default=E.DATA)
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=1)
    args = parser.parse_args()
    if args.workers != 1 and not args.compare:
        parser.error("concurrency is for verification only")
    run(args.cache, args.data, args.out, args.workers)
    if args.compare:
        audit(args.data, args.out)
        print("identical object and decision replay")
