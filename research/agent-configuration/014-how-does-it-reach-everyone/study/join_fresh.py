#!/usr/bin/env python3
"""Q26 (Amendment 4): does `gal join` carry a company's rule onto a machine that starts empty, as a CI job does?

    python3 -I join_fresh.py GAL OUT.json claude=PATH codex=PATH gemini=PATH opencode=PATH

GAL is the released program. Each cell gets a new home folder and a PATH that holds GAL, that one agent and the system's
folders. `gal try` asks no model. Only made-up data is used; the output holds no path of the computer it ran on.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RULES = """[[control]]
on = { effect = "read", target = "~/.acme-keys/*" }
decide = "deny"
say = "Acme's keys are never opened by an agent."

[end]
"""


def run(args, home, path, cwd, seconds=240):
    env = {"HOME": str(home), "PATH": path, "TERM": "dumb", "LANG": "C.UTF-8"}
    try:
        done = subprocess.run(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=seconds)
    except subprocess.TimeoutExpired:
        return None, f"no end after {seconds} s"
    return done.returncode, (done.stdout + done.stderr).strip()


def main():
    gal, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    agents = dict(part.split("=", 1) for part in sys.argv[3:])
    node = shutil.which("node")
    work = Path(tempfile.mkdtemp(prefix="join-fresh-"))
    # The system's programs without any agent: an agent that someone installed for the whole computer mustn't count in a cell.
    system = work / "system"
    system.mkdir()
    for folder in ("/usr/local/bin", "/usr/bin", "/bin"):
        for one in Path(folder).iterdir():
            if one.name not in ("claude", "codex", "gemini", "opencode", "agy", "gal") and not (system / one.name).exists():
                (system / one.name).symlink_to(one)

    def clean(text):
        return text.replace(str(work), "<work>").replace(os.path.expanduser("~"), "<home>")

    tools = work / "tools"
    tools.mkdir()
    shutil.copy(gal, tools / "gal")
    company = work / "company"
    (company / "home").mkdir(parents=True)
    (company / "company-rules.gal").write_text(RULES)
    code, text = run(["gal", "sign", "company-rules.gal", "--as", "Acme", "--until", "2027-03-01"], company / "home", f"{tools}:{system}", company)
    key = re.search(r"--key\s+(\S+)", text)
    if code != 0 or not key or not (company / "company.gal").is_file():
        sys.exit(f"gal sign failed ({code}): {clean(text)}")
    key = key.group(1)
    result = {"gal": run(["gal", "--version"], work, f"{tools}:{system}", work)[1], "cells": []}

    for name, program in [*agents.items(), ("none", None)]:
        home, project, bin_ = work / name / "home", work / name / "project", work / name / "bin"
        for folder in (home, project, bin_):
            folder.mkdir(parents=True)
        cell = {"agent": name}
        if program:
            (bin_ / name).symlink_to(os.path.abspath(program))
        if node:  # some agents are node programs; only node itself, not its folder, which can hold other agents
            (bin_ / "node").symlink_to(node)
        path = f"{tools}:{bin_}:{system}"
        if program:
            cell["version"] = clean(run([name, "--version"], work / name / "home.version", path, work)[1]).split("\n")[-1][:80]
        run(["git", "init", "-q", "."], home, path, project)
        code, text = run(["gal", "join", str(company / "company.gal"), "--key", key], home, path, project)
        cell["join_exit"], cell["join_said"] = code, clean(text)
        cell["written"] = sorted(str(p.relative_to(home)) for p in home.rglob("*") if p.is_file())[:40]
        if program:
            code, text = run(["gal", "try", "--company", "--for", name], home, path, project, seconds=420)
            cell["try_exit"], cell["try_said"] = code, clean(text)
        result["cells"].append(cell)
        print(name, "join", cell["join_exit"], "try", cell.get("try_exit"), flush=True)

    out.write_text(json.dumps(result, indent=1) + "\n")


main()
