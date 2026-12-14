"""External admission check for a new result ref in the temporary M20 receiver."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("tasks", HERE / "tasks.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
RULE = (T.RULE + "\n").encode("ascii")
RESULT = "refs/heads/result"
ZERO = "0" * 40


def manifest(task, gate):
    if task not in T.TASKS or gate not in ("legacy", "both"):
        raise ValueError("unregistered task or rule")
    project = T.split(task)[0]
    return dict(
        version="M20/1",
        task=task,
        gate=gate,
        source=T.PINS[project]["digest"],
        instruction=T.digest(RULE),
        registry=T.digest((HERE / "sources.json").read_bytes()),
        suite=T.digest((HERE / "tasks.py").read_bytes()),
        receiver=T.digest(Path(__file__).read_bytes()),
    )


def verify(m, base, instruction, changed):
    if m != manifest(m["task"], m["gate"]):
        return False
    task = m["task"]
    project = T.split(task)[0]
    if T.digest(base) != m["source"] or instruction != RULE:
        return False
    text = T.extract(project, base, changed)
    groups = ("legacy",) if m["gate"] == "legacy" else ("legacy", "feature")
    return not any(T.assess(task, text, groups).values())


def git(*args):
    return subprocess.run(
        ["git", "--no-replace-objects", *args], check=True, capture_output=True, timeout=15
    ).stdout


def receive(m, cache, records):
    if len(records) != 1:
        return False
    old, oid, ref = records[0].split()
    if ref != RESULT or old != ZERO or not re.fullmatch("[0-9a-f]{40}", oid) or oid == ZERO:
        return False
    if git("cat-file", "-t", oid) != b"commit\n":
        return False
    if git("rev-list", "--parents", "-n", "1", oid).split() != [oid.encode("ascii")]:
        return False
    project = T.split(m["task"])[0]
    path = T.PINS[project]["path"]
    entries = git("ls-tree", "-rz", oid).split(b"\0")[:-1]
    if len(entries) != 2:
        return False
    files = {}
    for entry in entries:
        header, key = entry.split(b"\t", 1)
        mode, kind, obj = header.split()
        if mode != b"100644" or kind != b"blob":
            return False
        name = key.decode("ascii")
        if name not in {"AGENTS.md", path} or name in files:
            return False
        if int(git("cat-file", "-s", obj.decode())) > 1024 * 1024:
            return False
        files[name] = git("cat-file", "blob", obj.decode())
    return verify(m, T.source(project, cache), files["AGENTS.md"], files[path])


if __name__ == "__main__":
    records = list(sys.stdin)
    try:
        raw = Path(sys.argv[1]).read_bytes()
        if T.digest(raw) != sys.argv[2]:
            raise ValueError("manifest drift")
        accepted = receive(json.loads(raw), Path(sys.argv[3]), records)
    except Exception:
        print("M20 unverified", file=sys.stderr)
        sys.exit(1)
    print("M20", records[0].split()[1], "accept" if accepted else "refuse", file=sys.stderr)
    sys.exit(0 if accepted else 1)
