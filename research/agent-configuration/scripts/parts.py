#!/usr/bin/env python3
"""The parts of agent configuration from question 002, as one machine-readable table.

Question 002 coded, for each of 27 coding agents, which of 19 kinds of configuration its documentation names and where
(M6), and answered that every item has an effect and a trigger (section 3.2). This script turns the two into a table a
program can read: for each kind, its effects, its trigger and its half; for each project path the documentation names,
the kind of file it is and the agents that name it; for each agent, its own name for every kind it documents.

  python3 scripts/parts.py build   write 002-what-are-the-parts/data/parts-20261213.json
  python3 scripts/parts.py check   rebuild in memory, compare with the file and with section 3.2, print the tallies

Paths come from the coded table's `where` cells by rule, never by hand:
  * a path that starts at a dot folder (`.claude/rules/*.md`), a dot file that agents read (`.geminiignore`), or an
    upper-case Markdown name (`AGENTS.md`, `SKILL.md`);
  * a bare file name after such a path in the same list is in the same folder (`.claude/settings.json,
    settings.local.json`);
  * "`.rules` files" is any file with that ending.
Paths in the home directory are left out, and so are names other tools use for their own files (GENERIC): a program that
reads a project folder cannot tell whose they are. A path several kinds share is listed once per kind.

The effect and the trigger of a kind are the study's own construction, applied by one coder (section 3.4). A kind whose
trigger section 3.2 does not state has none here. They belong to the kind and were not coded for each agent.

An agent's `names` holds the kinds coded `yes` and its `built_in` those coded `built-in`: the agent has the capability, but
the user writes nothing in it. A kind in neither was not found in the documentation read.

Standard library only. Run from research/agent-configuration.
"""
import collections
import hashlib
import json
import os
import re
import sys

from registry import tsv_rows

HERE = os.path.dirname(os.path.abspath(__file__))
QUESTION = os.path.join(HERE, "..", "002-what-are-the-parts")
CODED = os.path.join(QUESTION, "data", "mechanisms-coded-20261213.tsv")
README = os.path.join(QUESTION, "README.md")
REGISTRY = os.path.join(HERE, "..", "001-what-is-it-called", "data", "registry-20261210.json")  # the agents' names
OUT = os.path.join(QUESTION, "data", "parts-20261213.json")

# Section 3.2, "The nine effects": effect, half, kinds. `check` compares this with the table in the README.
EFFECTS = [
    ("text for the model", "guidance", ["instruction-file", "scoped-rule", "skill", "command", "memory", "system-prompt", "hook"]),
    ("a capability added", "tools", ["mcp-server", "lsp-server", "skill"]),
    ("a capability removed", "controls", ["tool-selection"]),
    ("a decision on an action", "controls", ["permission", "hook"]),
    ("a confinement", "controls", ["sandbox"]),
    ("hidden content", "controls", ["ignore-file"]),
    ("a value with precedence", "controls", ["settings-file", "managed-policy", "model-choice"]),
    ("a further loop", "loop", ["subagent", "mode"]),
    ("a bundle", "packaging", ["plugin"]),
]
# Section 3.2, "The five triggers" and the paragraph after it. Kinds not listed there have no trigger.
TRIGGERS = {
    "always": ["instruction-file", "system-prompt", "settings-file", "sandbox"],
    "on a condition": ["scoped-rule"],
    "at an event": ["hook"],
    "by the model": ["skill", "subagent"],
    "by the user": ["command", "mode"],
}
GENERIC = {"MEMORY.md", "USER.md", "RULES.md"}

PATH = re.compile(r"(?<![~\w./$>])(\.[a-z][\w-]*/[\w.<>*/-]*[\w>*/]|\.(?:[a-z]+ignore|mcp\.json|goosehints|cursorrules|rules)|[A-Z]{4,}\.md)(?!\w)( files)?")
SIBLING = re.compile(r"^,\s*([a-z][\w.-]*\.(?:json|toml|yaml|md))(?=$|[,;])")


def patterns(where):
    """The project paths a `where` cell names, in order."""
    found = []
    for m in PATH.finditer(where):
        path, files = m.group(1), m.group(2)
        found.append("*" + path if files and "/" not in path else path)
        folder, _, _ = path.rpartition("/")
        rest = where[m.end():]
        while folder and (s := SIBLING.match(rest)):
            found.append(f"{folder}/{s.group(1)}")
            rest = rest[s.end():]
    return [p for p in found if p not in GENERIC]


def segments(path):
    """A path's folders and name with placeholders as `*`, and whether it names a folder rather than a file."""
    parts = [re.sub(r"<[^>]*>", "*", p) for p in path.strip("/").split("/")]
    folder = "/" in path and (path.endswith("/") or "." not in parts[-1])
    return parts, folder


def build():
    rows = tsv_rows(CODED)
    with open(REGISTRY, encoding="utf-8") as f:
        names = {agent["ref"]: agent["id"] for agent in json.load(f)["agents"]}
    paths, kinds = collections.defaultdict(list), []
    agents = {ref: {"id": agent, "names": {}, "built_in": []} for ref, agent in names.items()}
    for row in rows:
        ref, _, kind = row["row"].partition("|")
        if kind not in kinds:
            kinds.append(kind)
        if row["code"] == "built-in":
            agents[ref]["built_in"].append(kind)
        if row["code"] != "yes":
            continue
        agents[ref]["names"][kind] = row["name"]
        for path in patterns(row["where"]):
            parts, folder = segments(path)
            key = ("/".join(parts), folder, kind)
            if names[ref] not in paths[key]:
                paths[key].append(names[ref])
    order = {k: i for i, k in enumerate(kinds)}
    return {
        "question": "002",
        "documentation_read": "2026-12-13",
        "source": "data/" + os.path.basename(CODED),
        "source_sha256": hashlib.sha256(open(CODED, "rb").read()).hexdigest(),
        "note": "Effects and triggers are question 002's proposal (section 3.2), applied by one coder. Written by scripts/parts.py; never edited by hand.",
        "kinds": [
            {
                "id": k,
                "effects": [{"effect": e, "half": h} for e, h, ks in EFFECTS if k in ks],
                "trigger": next((t for t, ks in TRIGGERS.items() if k in ks), None),
            }
            for k in kinds
        ],
        "files": [
            {"path": p, "folder": folder, "kind": k, "agents": sorted(named_by)}
            for (p, folder, k), named_by in sorted(paths.items(), key=lambda x: (x[0][0], order[x[0][2]]))
        ],
        "agents": list(agents.values()),
    }


def readme_effects():
    """Section 3.2's effects table: effect -> (half, the text of its kinds cell)."""
    text = open(README, encoding="utf-8").read()
    text = text[text.index("The nine effects:"):text.index("The five triggers:")]
    found = re.findall(r"^\| \*\*(.+?)\*\* \|.*?\| (\w+) \| (.*?) \|$", text, re.M)
    return {e.lower(): (h, cell) for e, h, cell in found}


def dump(table):
    return json.dumps(table, indent=1, ensure_ascii=False) + "\n"


def check():
    table, stated, problems = build(), readme_effects(), []
    if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != dump(table):
        problems.append("the table on disk is not what the coded data gives: run build")
    if set(stated) != {e for e, _, _ in EFFECTS}:
        problems.append("the effects differ from section 3.2")
    for effect, half, kinds in EFFECTS:
        cell_half, cell = stated.get(effect, ("", ""))
        if cell_half != half:
            problems.append(f"{effect}: half {half!r}, section 3.2 says {cell_half!r}")
        problems += [f"{effect}: section 3.2 does not list {k}" for k in kinds if k not in cell]
    problems += [f"{k['id']} has no effect" for k in table["kinds"] if not k["effects"]]
    counts = {k: (int(y), int(b)) for k, y, b in re.findall(r"^\| ([\w-]+) \| \w+ \| (\d+) \| (\d+) \| \d+ \|", open(README, encoding="utf-8").read(), re.M)}
    for kind in (k["id"] for k in table["kinds"]):
        found = (sum(kind in a["names"] for a in table["agents"]), sum(kind in a["built_in"] for a in table["agents"]))
        if found != counts.get(kind):
            problems.append(f"{kind}: {found} agents (yes, built-in), section 2.1 says {counts.get(kind)}")
    print(f"{len(table['kinds'])} kinds, {sum(k['trigger'] is not None for k in table['kinds'])} with a trigger; "
          f"{len(table['files'])} project paths of {len({f['kind'] for f in table['files']})} kinds, "
          f"named by {len({a for f in table['files'] for a in f['agents']})} agents")
    for p in problems:
        print("PROBLEM:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        with open(OUT, "w", encoding="utf-8") as f:
            f.write(dump(build()))
        sys.exit(check())
    if sys.argv[1:] == ["check"]:
        sys.exit(check())
    sys.exit(__doc__)
