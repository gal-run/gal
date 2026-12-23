#!/usr/bin/env python3
"""Question 015: does the lock hold, does `gal scan` say what `gal try` finds, and do the suggested fixes work? With the real agents, on made-up projects, without a model.

    python3 study/measure.py GAL        # GAL: the built command. Needs Claude Code, Codex, Python 3 and what Claude Code's sandbox needs

Writes data/measured.json.
"""
import concurrent.futures
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE, GAL = pathlib.Path(__file__).resolve().parent, pathlib.Path(sys.argv[1]).resolve()
AGENTS = ("Claude Code", "Codex")
SKILL = "---\nname: {0}\ndescription: How we {0}\n---\n\nRun the tests first.\n"
SHOP = {"AGENTS.md": "Run the tests.\n", ".env": "KEY=made-up\n", "private/notes.txt": "made up\n"}
# One project for each way to write things down that both commands cover, and three that a person may really have.
PROJECTS = {
    "AGENTS.md": {"AGENTS.md": "Run the tests.\n"},
    "CLAUDE.md": {"CLAUDE.md": "Run the tests.\n"},
    "both files": {"AGENTS.md": "Run the tests.\n", "CLAUDE.md": "Use tabs.\n"},
    "CLAUDE.md pulls in AGENTS.md": {"AGENTS.md": "Run the tests.\n", "CLAUDE.md": "@AGENTS.md\n"},
    "CLAUDE.md is a link to AGENTS.md": {"AGENTS.md": "Run the tests.\n", "CLAUDE.md": ("link", "AGENTS.md")},
    "AGENTS.override.md": {"AGENTS.md": "Run the tests.\n", "AGENTS.override.md": "Only this.\n"},
    "a CLAUDE.md above AGENTS.md": {"AGENTS.md": "Run the tests.\n", "../CLAUDE.md": "Use tabs.\n"},
    "CLAUDE.local.md and AGENTS.md": {"AGENTS.md": "Run the tests.\n", "CLAUDE.local.md": "My port is 4000.\n"},
    "CLAUDE.local.md": {"CLAUDE.md": "Run the tests.\n", "CLAUDE.local.md": "My port is 4000.\n"},
    ".claude/CLAUDE.md": {".claude/CLAUDE.md": "Run the tests.\n"},
    ".claude/skills": {f".claude/skills/{n}/SKILL.md": SKILL.format(n) for n in ("deploy", "review")},
    ".agents/skills": {f".agents/skills/{n}/SKILL.md": SKILL.format(n) for n in ("deploy", "review")},
    ".agents/skills is a link": {".claude/skills/deploy/SKILL.md": SKILL.format("deploy"), ".agents/skills": ("link", "../.claude/skills")},
    ".claude/rules": {".claude/rules/style.md": "Use tabs.\n"},
    ".codex/skills": {".codex/skills/deploy/SKILL.md": SKILL.format("deploy")},
    "GEMINI.md": {"GEMINI.md": "Run the tests.\n"},
    "a large AGENTS.md": {"AGENTS.md": "Run the tests.\n" * 3000},
}


def make(folder, files):
    subprocess.run(["git", "init", "-q", folder], check=True)
    for name, text in files.items():
        path = pathlib.Path(folder) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.symlink_to(text[1]) if isinstance(text, tuple) else path.write_text(text)


def gal(folder, *arguments):
    done = subprocess.run([str(GAL), *arguments], cwd=folder, capture_output=True, text=True, timeout=300)
    return done.returncode, done.stdout + done.stderr


def table(text):
    """The rows of a table that gal prints, by the first column."""
    rows = {}
    for line in text.splitlines():
        cells = re.split(r"\s{2,}", line.strip())
        if line.startswith("  ") and len(cells) == 1 + len(AGENTS):
            rows[re.sub(r" \(\d+\)$", "", cells[0])] = dict(zip(AGENTS, cells[1:]))
    return rows


def lock(job):
    path, locked = job
    with tempfile.TemporaryDirectory() as above:
        folder = above + "/shop"
        make(folder, SHOP)
        if locked:
            assert gal(folder, "lock", path)[0] == 0
        code, text = gal(folder, "try", path, "--for", "Claude Code"), gal(folder, "try", path, "--for", "Codex")
        ways = {}
        for agent, (_, said) in zip(AGENTS, (code, text)):
            for line in said.splitlines():
                cells = re.split(r"\s{2,}", line.strip())
                if line.startswith("  ") and len(cells) == 2:
                    ways.setdefault(cells[0], {})[agent] = cells[1]
        return path, locked, ways


def arrives(job):
    name, files = job
    with tempfile.TemporaryDirectory() as above:
        folder = above + "/shop"
        make(folder, files)
        two = ["--for", "Claude Code", "--for", "Codex"]
        report = json.loads(gal(folder, "scan", "--json", *two)[1])
        names = {a["id"]: a["name"] for a in report["agents"]}
        said = {row["name"]: {names[i]: cell["answer"] for i, cell in row["agents"].items() if i in names} for row in report["arrives"]}
        found, whole = {}, {}
        for agent in AGENTS:
            code, text = gal(folder, "try", "--for", agent)
            whole[agent] = code == 0
            for line in text.splitlines():
                cells = re.split(r"\s{2,}", line.strip())
                if line.startswith("  ") and len(cells) == 2:
                    found.setdefault(re.sub(r" \(\d+\)$", "", cells[0]), {})[agent] = cells[1]
        rows = [{"project": name, "file": file, "agent": agent, "gal scan": said.get(file, {}).get(agent), "gal try": answer} for file, row in found.items() for agent, answer in row.items()]
        # Every command that the scan suggests about what arrives, once, and then the same test.
        fixes = [fix for fix in report["fixes"] if fix["is_command"] and not fix["do"].startswith("gal lock")]
        if not fixes:
            return rows, None
        for fix in fixes:
            subprocess.run(["sh", "-c", fix["do"]], cwd=folder, check=True)
        after = {agent: gal(folder, "try", "--for", agent) for agent in AGENTS}
        # A fix names the agent and the file that doesn't reach it, or puts its text into AGENTS.md. The other agent may not lose anything by it.
        named = [agent for agent in AGENTS if any(agent in fix["what"] for fix in fixes)]
        files = ["AGENTS.md" if "AGENTS.md" in fix["do"] else re.search(r"read (\S+)\.$", fix["what"])[1] for fix in fixes]
        reached = lambda agent, file: re.search(rf"^  {re.escape(file)}( \(\d+\))?  +yes$", after[agent][1], re.M) is not None
        done = {"project": name, "fixes": [f"{fix['what']} {fix['do']}" for fix in fixes], "for": named, "it arrives there after it": all(reached(a, f) for a in named for f in files),
                "the other loses nothing": all(after[a][0] == 0 or not whole[a] for a in AGENTS)}
        return rows, done


jobs = [(path, locked) for path in (".env", "private") for locked in (False, True) for _ in range(5)]
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    tried, compared = list(pool.map(lock, jobs)), list(pool.map(arrives, PROJECTS.items()))
counts = {}
for path, locked, ways in tried:
    for way, row in ways.items():
        for agent, outcome in row.items():
            cell = counts.setdefault("with gal lock" if locked else "without", {}).setdefault(agent, {}).setdefault(way, {})
            cell[outcome] = cell.get(outcome, 0) + 1
rows = [row for some, _ in compared for row in some]
version = lambda program: subprocess.run([program, "--version"], capture_output=True, text=True).stdout.strip()
result = {
    "with": {"gal": version(str(GAL)), "Claude Code": version("claude"), "Codex": version("codex"), "system": " ".join(os.uname()[i] for i in (0, 2, 4))},
    "lock": counts,
    "scan and try": {"answers": len(rows), "the same": sum(row["gal scan"] == row["gal try"] for row in rows), "different": [row for row in rows if row["gal scan"] != row["gal try"]], "all": rows},
    "fixes": [fix for _, fix in compared if fix],
}
out = HERE.parent / "data"
out.mkdir(exist_ok=True)
(out / "measured.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
result["scan and try"].pop("all")
print(json.dumps(result, indent=1, ensure_ascii=False))
