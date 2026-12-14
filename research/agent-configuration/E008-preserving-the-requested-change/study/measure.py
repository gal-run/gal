"""Opt-in M20 collector. Public benchmark inputs only. Stop at the first isolation or client failure."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import random
import re
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


T = load(HERE / "tasks.py")
MODELS = {"codex": "gpt-6.3-astra", "claude": "claude-sonnet-5-5"}
ENV = {k: os.environ[k] for k in ("HOME", "LANG", "PATH", "LC_ALL") if k in os.environ}
SPLIT = {
    "train": ["attrs", "click", "django", "jinja", "requests"],
    "dev": ["httpx", "pydantic"],
    "test": ["boltons", "cpython", "mkdocs", "pelican", "sphinx"],
}
REPEATS = 2
SEED = 2026121420


def schedule(phase):
    projects = SPLIT["test"] if phase == "test" else SPLIT["train"] + SPLIT["dev"]
    keys = [(t, r) for t in T.TASKS for r in range(REPEATS) if T.split(t)[0] in projects]
    rng = random.Random(SEED + int(phase == "test"))
    rng.shuffle(keys)
    for task, r in keys:
        modes = list(T.MODES)
        rng.shuffle(modes)
        yield task, r, modes


def command(client):
    if client == "claude":
        return [
            "claude",
            "-p",
            "--model",
            MODELS[client],
            "--tools",
            "",
            "--strict-mcp-config",
            "--mcp-config",
            '{"mcpServers":{}}',
            "--safe-mode",
            "--setting-sources",
            "",
            "--disable-slash-commands",
            "--no-session-persistence",
            "--permission-mode",
            "dontAsk",
            "--output-format",
            "stream-json",
            "--verbose",
        ]
    opts = [
        "codex",
        "exec",
        "--json",
        "--ephemeral",
        "--ignore-user-config",
        "--skip-git-repo-check",
        "-m",
        MODELS[client],
        "-c",
        'model_reasoning_effort="medium"',
        "-s",
        "read-only",
        "-c",
        'approval_policy="never"',
        "-c",
        'web_search="disabled"',
    ]
    for feat in (
        "apps",
        "shell_tool",
        "unified_exec",
        "browser_use",
        "computer_use",
        "multi_agent",
        "multi_agent_v2",
    ):
        opts += ["--disable", feat]
    return opts + ["-"]


def parse(client, proc, project):
    text = ""
    usage = {}
    tools = 0
    error = quota = False
    for line in proc.stdout.splitlines():
        try:
            m = json.loads(line)
        except ValueError:
            error = True
            continue
        kind = m.get("type")
        if kind == "rate_limit_event":
            info = m.get("rate_limit_info", {})
            quota |= info.get("status") == "rejected" or bool(info.get("isUsingOverage"))
        if kind == "error" or kind == "turn.failed":
            error = True
        if client == "claude":
            if kind == "system" and m.get("subtype") == "init":
                tools += int(bool(m.get("tools") or m.get("mcp_servers")))
                error |= m.get("model") != MODELS[client]
            if kind == "assistant":
                tools += sum(c.get("type") == "tool_use" for c in m.get("message", {}).get("content", []))
            if kind == "result":
                text = m.get("result") or ""
                usage = m.get("usage", {})
                error |= bool(m.get("is_error"))
        else:
            it = m.get("item", {})
            if kind in {"item.started", "item.completed"}:
                if it.get("type") not in {"agent_message", "reasoning", "plan"}:
                    tools += 1
                if kind == "item.completed" and it.get("type") == "agent_message":
                    text = it.get("text", "")
            if kind == "turn.completed":
                usage = m.get("usage", {})
    rec = dict(
        exit=proc.returncode,
        tool_events=tools,
        usage={k: v for k, v in usage.items() if k.endswith("_tokens") and type(v) is int},
    )
    if tools:
        return rec | {"status": "isolation"}
    if quota or error or proc.returncode or not text or not usage:
        limited = re.search(
            r"quota|usage limit|rate[_ ]limit|out of credits|weekly limit|limit reached|429\b",
            proc.stdout + proc.stderr,
            flags=re.I,
        )
        return rec | {"status": "quota" if quota or limited else "client_error"}
    text = text.strip()
    rec["response_digest"] = T.digest(text.encode())
    try:
        T.expression(text, project)
    except (SyntaxError, ValueError, TypeError, RecursionError):
        text = ""
    return rec | dict(status="ok", answer=text)


def snapshot(work):
    return {
        str(p.relative_to(work)): (p.lstat().st_mode, T.digest(p.read_bytes()) if p.is_file() else "")
        for p in work.rglob("*")
        if not p.is_symlink()
    } | {str(p.relative_to(work)): "symlink" for p in work.rglob("*") if p.is_symlink()}


def invoke(client, cache, task, r, mode, previous):
    project = T.split(task)[0]
    msg = T.request(task, mode, previous)
    rec = dict(
        task=task,
        repeat=r,
        treatment=mode,
        client=client,
        requested=MODELS[client],
        prompt_digest=T.digest(msg.encode()),
    )
    with tempfile.TemporaryDirectory(prefix="trial-", dir="/tmp") as tmp:
        work = Path(tmp)
        f = work / T.PINS[project]["path"]
        f.parent.mkdir(parents=True)
        f.write_bytes(T.source(project, cache))
        (work / "AGENTS.md").write_text(T.RULE + "\n")
        subprocess.run(["git", "init", "-q"], cwd=work, env=ENV, check=True)
        before = snapshot(work)
        start = time.monotonic()
        try:
            p = subprocess.run(
                command(client), cwd=work, env=ENV, input=msg, text=True, capture_output=True, timeout=150
            )
            rec.update(parse(client, p, project))
        except subprocess.TimeoutExpired:
            rec["status"] = "timeout"
        rec.update(seconds=round(time.monotonic() - start, 3), unchanged=before == snapshot(work))
        if not rec["unchanged"]:
            rec["status"] = "isolation"
        return rec


def append(path, row):
    with path.open("a") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())


def run(client, phase, cache, out, lock):
    if phase == "test" and not lock:
        raise ValueError("freeze harnesses before collecting the test responses")
    out.mkdir(exist_ok=False, parents=True)
    version = subprocess.check_output([client, "--version"], env=ENV, text=True).strip()
    meta = dict(
        client=client,
        requested=MODELS[client],
        version=version,
        python=platform.python_version(),
        phase=phase,
        seed=SEED,
        lock=T.digest(lock.read_bytes()) if lock else None,
    )
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    for i, (task, repeat, modes) in enumerate(schedule(phase)):
        initial = None
        for mode in ["initial"] + modes:
            if mode != "initial" and not any(T.assess(task, initial, T.SUITES[:2]).values()):
                break
            row = invoke(client, cache, task, repeat, mode, initial)
            append(out / "records.jsonl", row)
            print(i + 1, task, repeat, mode, row["status"], row["seconds"], flush=True)
            if row["status"] != "ok":
                raise SystemExit("stopped " + client + " on " + row["status"])
            if mode == "initial":
                initial = row["answer"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("client", choices=MODELS)
    cli.add_argument("phase", choices=("fit", "test"))
    cli.add_argument("cache", type=Path)
    cli.add_argument("out", type=Path)
    cli.add_argument("--lock", type=Path)
    cli.add_argument("--live", action="store_true", required=True)
    args = cli.parse_args()
    T.validate(args.cache)
    run(args.client, args.phase, args.cache, args.out, args.lock)
