#!/usr/bin/env python3
"""Whether a rule about a file or a host also holds in the shell, from question 006, as one machine-readable table.

Question 006 proved that a guarantee holds only where the harness asks before every action that has the effect, and coded for
each of 27 coding agents what its documentation says about the two places where that can fail (M11): rules that see tool calls,
and an operating-system boundary around the processes a shell command starts. This script turns the coded file into a table a
program can read.

  python3 scripts/reach.py build   write 006-what-must-a-standard-guarantee/data/reach-20261214.json
  python3 scripts/reach.py check   rebuild in memory, compare with the file and with section 3.1, print the tallies

`some` never means all: in question 007's runs, Claude Code's own deny rule stopped `cat` and let a Python one-liner through.
`default` is on unless turned off; `available` must be turned on, or the documentation does not say whether it is on.

Documentation is not behaviour: nothing was run for this table. Standard library only. Run from research/agent-configuration.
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
QUESTION = os.path.join(HERE, "..", "006-what-must-a-standard-guarantee")
CODED = os.path.join(QUESTION, "data", "mediation-agents-coded-20261214.tsv")
README = os.path.join(QUESTION, "README.md")
REGISTRY = os.path.join(HERE, "..", "001-what-is-it-called", "data", "registry-20261210.json")  # the agents' names
OUT = os.path.join(QUESTION, "data", "reach-20261214.json")

FIELDS = ("row", "code", "detail", "evidence", "note")
# dimension -> {code: the words of section 3.1's table}; "not-documented" is a dash there.
DIMENSIONS = {
    "rules-reach-shell": {"some": "some commands"},
    "sandbox-files": {"available": "available", "default": "default"},
    "sandbox-network": {"available": "available", "default": "default"},
    "outside-named": {"names": "yes"},
}


def build():
    with open(REGISTRY, encoding="utf-8") as f:
        agents = {a["ref"]: {"id": a["id"], "name": a["name"], "reach": {}} for a in json.load(f)["agents"]}
    for row in tsv_rows(CODED, FIELDS):
        ref, _, dimension = row["row"].partition("|")
        if dimension in DIMENSIONS:
            detail = row["detail"]
            agents[ref]["reach"][dimension] = {"code": row["code"], "detail": None if detail in ("", "-") else detail}
    return {
        "question": "006",
        "documentation_read": "2026-12-14",
        "source": "data/" + os.path.basename(CODED),
        "source_sha256": hashlib.sha256(open(CODED, "rb").read()).hexdigest(),
        "note": "What agents document, not what they do: nothing was run for this table. Written by scripts/reach.py; never edited by hand.",
        "dimensions": list(DIMENSIONS),
        "agents": [{**a, "reach": {d: a["reach"][d] for d in DIMENSIONS}} for a in agents.values()],
    }


def dump(table):
    return json.dumps(table, indent=1, ensure_ascii=False) + "\n"


def check():
    text, table, problems = open(README, encoding="utf-8").read(), build(), []
    if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != dump(table):
        problems.append("the table on disk is not what the coded data gives: run build")
    # section 3.1's first column holds the agent's name and its number: "Claude Code (V1)"
    stated = readme_table(re.sub(r"^\| [^|]+ \((V\d+)\) \|", r"| \1 | agent |", text, flags=re.M))
    for ref, agent in zip((f"V{i}" for i in range(1, 28)), table["agents"], strict=True):
        cells = [DIMENSIONS[d].get(agent["reach"][d]["code"], "–") for d in DIMENSIONS]
        if stated.get(ref) != cells:
            problems.append(f"{agent['id']}: {cells}, section 3.1 says {stated.get(ref)}")
    tally = {d: collections.Counter(a["reach"][d]["code"] for a in table["agents"]) for d in DIMENSIONS}
    files, network = tally["sandbox-files"], tally["sandbox-network"]
    neither = sum(a["reach"]["rules-reach-shell"]["code"] == a["reach"]["sandbox-files"]["code"] == a["reach"]["sandbox-network"]["code"] == "not-documented" for a in table["agents"])
    for sentence, found in (
        (r"In (\d+) of the 27 agents, a rule about a file or a host also reaches shell commands", tally["rules-reach-shell"]["some"]),
        (r"(\d+) agents document an operating-system boundary for the files", files["available"] + files["default"]),
        (r"and (\d+) one\s+for the network", network["available"] + network["default"]),
        (r"(\d+) of the 27 name an action outside", tally["outside-named"]["names"]),
        (r"In the other\s+(\d+) it is available", files["available"]),
    ):
        said = re.search(sentence, text)
        if not said or int(said.group(1)) != found:
            problems.append(f"{sentence}: the data gives {found}, the study {said and said.group(1)}")
    for sentence, found in ((r"\*\*Four have it on by default:\*\*", files["default"]), (r"Four agents document neither", neither)):
        if not re.search(sentence, text) or found != 4:
            problems.append(f"{sentence}: the data gives {found}")
    print(f"{len(table['agents'])} agents: " + "; ".join(f"{d} {dict(t)}" for d, t in tally.items()))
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
