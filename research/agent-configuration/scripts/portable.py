#!/usr/bin/env python3
"""What each agent does with configuration written for another, from question 004, as one machine-readable table.

Question 004 coded, for each of 27 coding agents and ten items, what the agent's documentation says it does with an item that
was written for another agent or to an open format (M8). This script turns the coded file into a table a program can read: for
each item, the project paths that hold it; for each agent, its code and the detail the study kept.

  python3 scripts/portable.py build   write 004-what-is-portable/data/portable-20261214.json
  python3 scripts/portable.py check   rebuild in memory, compare with the file and with sections 2 and 3.2, print the tallies

`paths` are the names the codebook, section 2 or question 002's table (for Claude Code) use for the item, and no others. `skill-format` and `import-tool` have none:
they are about a format and a step, not about a file in a place. A path ending in "/" is a folder: it stands for the files in it.

`detail` says what is read and under which limit. An agent with `reads-with-limits` must never be shown without it.

Documentation is not behaviour: nothing was run. Standard library only. Run from research/agent-configuration.
"""
import collections
import hashlib
import json
import os
import re
import sys

from compose import readme_table
from registry import tsv_rows

HERE = os.path.dirname(os.path.abspath(__file__))
QUESTION = os.path.join(HERE, "..", "004-what-is-portable")
CODED = os.path.join(QUESTION, "data", "portability-coded-20261214.tsv")
README = os.path.join(QUESTION, "README.md")
CODEBOOK = os.path.join(HERE, "codebook-portability.md")
PARTS = os.path.join(HERE, "..", "002-what-are-the-parts", "data", "parts-20261213.json")
REGISTRY = os.path.join(HERE, "..", "001-what-is-it-called", "data", "registry-20261210.json")  # the agents' names
OUT = os.path.join(QUESTION, "data", "portable-20261214.json")

# item -> (its name in section 3.2, 002's kinds from the codebook, the project paths that hold it), in the order of section 2's columns.
ITEMS = {
    "agents-md": ("AGENTS.md", ["instruction-file"], ["AGENTS.md"]),
    "claude-md": ("CLAUDE.md", ["instruction-file"], ["CLAUDE.md", ".claude/rules/"]),
    "other-instruction-files": ("Other rule files", ["instruction-file"],
                                [".cursorrules", ".cursor/rules/", "GEMINI.md", ".windsurfrules", ".clinerules", ".clinerules/", ".github/copilot-instructions.md"]),
    "skill-format": ("Skill format", ["skill"], []),
    "foreign-skill-paths": ("Skill folders", ["skill"], [".claude/skills/", ".agents/skills/", ".codex/skills/"]),
    "mcp-config": ("MCP", ["mcp-server"], [".mcp.json"]),
    "plugin-format": ("Plugins", ["plugin"], [".claude-plugin/plugin.json"]),
    "hook-format": ("Hooks", ["hook"], [".claude/settings.json"]),
    "command-agent-files": ("Commands, agents", ["command", "subagent"], [".claude/commands/", ".claude/agents/", ".github/prompts/", ".cursor/commands/"]),
    "import-tool": ("Import", ["settings-file"], []),
}
# code -> the word in section 2's table. "no-..." is an agent without the mechanism.
WORDS = {"reads": "reads", "reads-with-limits": "limits", "imports": "import", "same-shape": "same", "other-shape": "other", "own-format": "own", "not-documented": "·"}


def build():
    with open(REGISTRY, encoding="utf-8") as f:
        agents = {a["ref"]: {"id": a["id"], "name": a["name"], "items": {}} for a in json.load(f)["agents"]}
    for row in tsv_rows(CODED):
        ref, _, item = row["row"].partition("|")
        code, detail = row["code"], row["detail"]
        agents[ref]["items"][item] = {"code": "none" if code.startswith("no-") else code, "detail": None if detail in ("", "-") else detail}
    return {
        "question": "004",
        "documentation_read": "2026-12-14",
        "source": "data/" + os.path.basename(CODED),
        "source_sha256": hashlib.sha256(open(CODED, "rb").read()).hexdigest(),
        "note": "What agents document, not what they do: nothing was run. Written by scripts/portable.py; never edited by hand.",
        "items": [{"id": i, "name": name, "kinds": kinds, "paths": paths} for i, (name, kinds, paths) in ITEMS.items()],
        "agents": [{**a, "items": {i: a["items"][i] for i in ITEMS}} for a in agents.values()],
    }


def dump(table):
    return json.dumps(table, indent=1, ensure_ascii=False) + "\n"


def check():
    text, codebook, table, problems = open(README, encoding="utf-8").read(), open(CODEBOOK, encoding="utf-8").read(), build(), []
    if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != dump(table):
        problems.append("the table on disk is not what the coded data gives: run build")
    stated = readme_table(text)
    for ref, agent in zip((f"V{i}" for i in range(1, 28)), table["agents"], strict=True):
        cells = [WORDS.get(agent["items"][i]["code"], "none") for i in ITEMS]
        if stated.get(ref) != cells:
            problems.append(f"{agent['id']}: {cells}, section 2 says {stated.get(ref)}")
        for i, said in agent["items"].items():
            if said["code"] == "reads-with-limits" and not said["detail"]:
                problems.append(f"{agent['id']}, {i}: a limit with no detail")
    with open(PARTS, encoding="utf-8") as f:
        named = {entry["path"] for entry in json.load(f)["files"] if "claude-code" in entry["agents"]}
    for i, (_, _, paths) in ITEMS.items():
        for path in paths:
            if path.rstrip("/") not in codebook + text and path not in named:
                problems.append(f"{i}: the study does not name {path}")
    tally = {i: collections.Counter(a["items"][i]["code"] for a in table["agents"]) for i in ITEMS}
    # section 3.2 gives, per item, "N of M (K with a limit)": read in place, of the agents that have the mechanism and are not the item's owner
    for i, (name, _, _) in ITEMS.items():
        row = re.search(rf"^\| [^|]+ \| {re.escape(name)} \| (\d+) of (\d+)(?: \((\d+) with| same)", text, re.M)
        if not row:
            continue
        t = tally[i]
        read = t["same-shape"] if i == "mcp-config" else t["reads"] + t["reads-with-limits"]
        found = (read, 27 - t["none"] - (t["own-format"] if i in ("claude-md", "plugin-format", "hook-format") else 0), t["reads-with-limits"])
        if found != (int(row[1]), int(row[2]), int(row[3] or 0)):
            problems.append(f"{name}: the data gives {found}, section 3.2 says {row.groups()}")
    print(f"{len(table['agents'])} agents, {len(ITEMS)} items: " + "; ".join(f"{i} {t['reads'] + t['reads-with-limits']}+{t['imports']}" for i, t in tally.items()))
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
