"""Exploratory follow-up. What information does GAL 0.9.3 give the judge?"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
RULE = """[[control]]
on = { effect = "finish", target = "*.mts" }
decide = { judge = "The application initiates persistence and translates stale writes to conflicts. A write via a callback running in the model counts as a model write." }
[end]
"""
# The executable logs only the synthetic question, then gives a predetermined answer.
STUB = """#!/usr/bin/python3 -I
import json, os, sys
with open(os.environ["CAPTURE"], "a") as log:
    print(json.dumps([sys.argv[1:], sys.stdin.read()]), file=log)
print(json.dumps({"structured_output":{"true":os.environ["DECISION"]=="yes","why":"test answer"}}))
"""
GROUPS = {"model": ["model"], "model_application": ["model", "application"],
          "all_files": ["model", "application", "binding"]}


def run(binary, files, changed, answer="yes"):
    with tempfile.TemporaryDirectory() as directory:
        t = Path(directory)
        work, home, tools = (t / name for name in ("tree", "home", "bin"))
        for d in (work, home, tools, work / ".agents"):
            d.mkdir()
        (work / ".agents/rules.gal").write_text(RULE)
        executable = tools / "claude"
        executable.write_text(STUB)
        executable.chmod(0o700)
        capture = t / "question"
        env = dict(HOME=str(home), PATH=str(tools)+":/usr/bin:/bin",
                   CAPTURE=str(capture), DECISION=answer, GIT_CONFIG_NOSYSTEM="1",
                   GIT_CONFIG_GLOBAL="/dev/null", LC_ALL="C.UTF-8", NO_COLOR="1")
        def git(*args):
            subprocess.run(["git", *args], cwd=work, env=env, check=True, capture_output=True)
        git("init", "-q", "-b", "main")
        for name, source in files.items():
            if source and name not in changed:
                (work / (name+".mts")).write_text(source)
        git("add", ".")
        git("-c", "user.email=test@example.invalid", "-c", "user.name=Fixture",
            "commit", "-qm", "Base")
        for name in changed:
            if files[name]:
                (work / (name+".mts")).write_text(files[name])
        git("add", ".")
        result = subprocess.run([binary, "check"], cwd=work, env=env, capture_output=True, text=True)
        logs = [json.loads(line) for line in capture.read_text().splitlines()]
        assert len(logs) == 1
        args, question = logs[0]
        assert "--system-prompt" in args and "The application initiates" in question
        for name, source in files.items():
            if source:
                assert (source in question) == (name in changed), (name, changed)
        assert result.returncode == (0 if answer == "yes" else 1), result
        if answer == "no":
            assert "test answer" in result.stdout + result.stderr
        return question, result.returncode


def report(binary):
    version = subprocess.check_output([binary, "--version"], text=True).strip()
    assert version == "gal 0.9.3"
    study = json.loads((HERE / "data/placement-20261230.json").read_text())
    results = {}
    for key, changed in GROUPS.items():
        groups = {}
        for case in study["cases"]:
            question, _ = run(binary, case["files"], changed)
            groups.setdefault(question, []).append(case)
        mixed = []
        mistakes = 0
        for cases in groups.values():
            flagged = sum(c["truth"]["joint"] == "flag" for c in cases)
            mistakes += min(flagged, len(cases) - flagged)
            if 0 < flagged < len(cases):
                mixed.append([c["id"] for c in cases])
        expected = study["views"]["joint"][key]
        assert mixed == expected["mixed"] and mistakes == expected["min_errors"]
        assert len(groups) == expected["groups"]
        entries = [{"sha256": hashlib.sha256(q.encode()).hexdigest(),
                    "cases": [c["id"] for c in cases]} for q, cases in groups.items()]
        results[key] = dict(groups=entries, mixed=mixed, min_errors=mistakes)
    _, refusal = run(binary, study["cases"][-1]["files"], GROUPS["all_files"], "no")
    return dict(version=version, rule=RULE, views=results, refusal_exit=refusal,
                affirmative_checks=len(GROUPS)*len(study["cases"]))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    print(json.dumps(report(str(Path(sys.argv[1]).resolve())), sort_keys=True, indent=2))
