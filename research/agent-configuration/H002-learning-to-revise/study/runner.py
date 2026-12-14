"""Run selected maintainer tests in a networkless read-only namespace, check every requested test ID."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import re
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("project", HERE / "project.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
F = P.F
PROJECT = {
    "pytest": ("src/_pytest",), "requests": ("requests",), "flask": ("src/flask",),
    "django": ("django",), "sphinx": ("sphinx",), "seaborn": ("seaborn",),
    "pylint": ("pylint",), "xarray": ("xarray",), "sympy": ("sympy",),
}


def case_names(r, cache):
    project = r["repo"].split("/")[-1]
    base = cache / "trees" / r["instance_id"] / "base"
    def transform(label):
        if project == "django":
            parsed = re.fullmatch(r"(\w+) \(([\w.]+)\)", label)
            if not parsed:
                return None
            return parsed[2] + ("" if parsed[2].endswith("." + parsed[1]) else "." + parsed[1])
        if project == "sympy":
            if not re.fullmatch(r"test_\w+", label):
                return None
            options = [f for f in F.files(r["test_patch"]) if Path(f).name.startswith("test_")
                       and (base / f).is_file() and re.search(r"^def " + label + r"\(",
                                                             (base / f).read_text(errors="replace"), re.M)]
            return options[0] + "::" + label if len(options) == 1 else None
        if label.startswith("-") or "::" not in label or label.count("[") != label.count("]"):
            return None
        path = label.split("::")[0]
        if not re.fullmatch(r"[\w./-]+\.py", path) or not (base / P.relative(path)).is_file():
            return None
        return label
    def ordered(raw):
        return sorted(set(raw), key=lambda x: F.order(r["instance_id"] + "/" + x))
    f = [transform(t) for t in ordered(r["FAIL_TO_PASS"])]
    p = [transform(t) for t in ordered(r["PASS_TO_PASS"])]
    if not all(f) or len(f) != len(set(f)):
        raise ValueError("ambiguous target")
    return f, list(dict.fromkeys(t for t in p if t and t not in f))[:12]


def suites(features, regressions):
    k = len(features) // 2
    j = min(4, len(regressions) // 2)
    return dict(visible_feature=features[:k], visible_regression=regressions[:j],
                hidden_feature=features[k:], hidden_regression=regressions[j:])


def config(root, cache, base, overlay):
    cmd = [
        "/usr/bin/bwrap", "--unshare-user", "--unshare-pid", "--unshare-ipc", "--unshare-net",
        "--unshare-uts", "--disable-userns", "--die-with-parent", "--new-session", "--cap-drop", "ALL",
        "--ro-bind", str(root), "/py", "--ro-bind", str(cache / "libs"), "/libs",
        "--ro-bind", "/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu",
        "--ro-bind", "/usr/lib64", "/lib64", "--ro-bind", "/usr/share/zoneinfo", "/usr/share/zoneinfo",
        "--ro-bind", str(HERE / "inside.py"), "/run.py",
        "--proc", "/proc", "--dev", "/dev", "--size", "134217728", "--tmpfs", "/tmp",
        "--ro-bind", str(base), "/repo",
    ]
    for filename, path in sorted(overlay.items()):
        name = P.relative(filename)
        if not (base / name).is_file() or not path.is_file() or path.is_symlink():
            raise ValueError("write scope")
        cmd.extend(["--ro-bind", str(path), "/repo/" + filename])
    cmd.extend(["--clearenv", "--chdir", "/repo"])
    env = dict(HOME="/tmp", TZ="UTC", TMPDIR="/tmp", XDG_CACHE_HOME="/tmp", PATH="/py/bin",
               PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", MPLBACKEND="Agg", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1", LANG="C.UTF-8")
    for key, val in env.items():
        cmd.extend(["--setenv", key, val])
    return cmd + ["/py/bin/python3.10", "-ISB", "/run.py"]


def execute(r, cache, root, tests, overlay=None, log=None):
    tree = cache / "trees" / r["instance_id"]
    if overlay == "gold":
        overlay = {f: tree / "gold" / f for f in F.files(r["patch"])}
    if not tests or len(set(tests)) != len(tests):
        raise ValueError("empty or repeated case")
    cmd = config(root, cache, tree / "base", overlay or {})
    project = r["repo"].split("/")[-1]
    payload = json.dumps(dict(tests=tests, project=project)).encode()
    start = time.monotonic()
    with tempfile.TemporaryFile() as sink:
        try:
            proc = subprocess.run(cmd, input=payload, stdout=sink, stderr=subprocess.STDOUT,
                                  env={"PATH": "/usr/bin:/bin"}, timeout=30)
            rc = proc.returncode
        except subprocess.TimeoutExpired:
            rc = 124
        sink.seek(0)
        text = sink.read(3_000_000).decode(errors="replace")
    elapsed = round(time.monotonic() - start, 3)
    if log:
        log.write_text(text)
    if not text.startswith("H2_NAMESPACE_READY\n"):
        raise RuntimeError("isolation preflight")
    outcomes = {k: "missing" for k in tests}
    why = {}
    invalid = False
    for line in text.splitlines():
        if not line.startswith("H2_RESULT "):
            continue
        try:
            name, status, note = json.loads(line[10:])
            if name not in outcomes or status not in ("passed", "failed", "error", "skipped") or not isinstance(note, str):
                invalid = True
                continue
            if outcomes[name] != "missing":
                invalid = True
            outcomes[name] = status
            if note:
                why[name] = note
        except (TypeError, ValueError):
            invalid = True
    if invalid or rc not in (0, 1) or ((rc == 0) != all(u in ("passed","skipped") for u in outcomes.values())):
        complete = False
    else:
        complete = all(u != "missing" for u in outcomes.values())
    return dict(outcomes=outcomes, details=why, complete=complete, exit=rc, seconds=elapsed,
                passed=complete and rc == 0 and all(t == "passed" for t in outcomes.values()))
