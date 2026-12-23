#!/usr/bin/env python3
"""Which published specification defines each kind of agent configuration, from question 005, as one machine-readable table.

Question 005 read 17 specifications and coded, for each of question 002's 19 kinds and four requirements of a control, whether
the specification defines it (M10), and counted how many of 27 coding agents support each specification. This script turns the
coded file and section 2's list of specifications into a table a program can read.

  python3 scripts/standard_table.py build   write 005-who-standardizes-what/data/standard-table-20261214.json
  python3 scripts/standard_table.py check   rebuild in memory, compare with the file, the coded support and section 2

`agents` is how many agents support the specification that defines the item, not how many support that item: a specification can
define a part of it only, and `detail` says which. What Agent Plugins defines only in its 1.1.0 draft counts 0, because the 11
agents support 1.0 (section 2).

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
QUESTION = os.path.join(HERE, "..", "005-who-standardizes-what")
CODED = os.path.join(QUESTION, "data", "standards-coded-20261214.tsv")
ADOPTION = os.path.join(QUESTION, "data", "adoption-coded-20261214.tsv")
FIRST_FOUR = os.path.join(HERE, "..", "001-what-is-it-called", "data", "standard-adoption-coded-20261210.tsv")
PARTS = os.path.join(HERE, "..", "002-what-are-the-parts", "data", "parts-20261213.json")  # the kinds, in 002's order
README = os.path.join(QUESTION, "README.md")
README_001 = os.path.join(HERE, "..", "001-what-is-it-called", "README.md")
OUT = os.path.join(QUESTION, "data", "standard-table-20261214.json")

FIELDS = ("row", "code", "detail", "evidence", "note")
REQUIREMENTS = ("event-set", "action-vocabulary", "decision-protocol", "combination-law")
# In section 2, C4's cell reads "In 1.1.0: hooks ..., action profiles, allow or deny, any deny wins": the draft no agent supports.
DRAFT_ONLY = {("C4", item) for item in ("hook", *REQUIREMENTS)}


def specifications(text):
    """Section 2's list: key -> name, steward, status, and how many of 27 agents support it."""
    found = {}
    for key, name, steward, status, support in re.findall(r"^\| (C\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| [^|]+ \| (\d+)[^|]*\|$", text, re.M):
        found[key] = {"id": key, "name": name.strip("` "), "steward": steward.strip(), "status": status.strip(), "agents": int(support)}
    return found


def build():
    specs = specifications(open(README, encoding="utf-8").read())
    with open(PARTS, encoding="utf-8") as f:
        kinds = [k["id"] for k in json.load(f)["kinds"]]
    items = {i: {"id": i, "defined_by": [], "left_open_by": []} for i in (*kinds, *REQUIREMENTS)}
    for row in tsv_rows(CODED, FIELDS):
        key, _, item = row["row"].partition("|")
        if row["code"] == "defines":
            draft = (key, item) in DRAFT_ONLY
            items[item]["defined_by"].append({"id": key, "agents": 0 if draft else specs[key]["agents"], "draft_only": draft, "detail": row["detail"]})
        elif row["code"] == "leaves-open":
            items[item]["left_open_by"].append(key)
    for item in items.values():
        item["defined_by"].sort(key=lambda d: (-d["agents"], int(d["id"][1:])))
        item["left_open_by"].sort(key=lambda key: int(key[1:]))
    return {
        "question": "005",
        "specifications_read": "2026-12-14",
        "source": "data/" + os.path.basename(CODED),
        "source_sha256": hashlib.sha256(open(CODED, "rb").read()).hexdigest(),
        "note": "What the specifications say and how many of 27 agents support each: by their own documentation, and for Agent Plugins 2 of the 11 by the standard's own list (question 001). Written by scripts/standard_table.py; never edited by hand.",
        "specifications": list(specs.values()),
        "items": list(items.values()),
    }


def dump(table):
    return json.dumps(table, indent=1, ensure_ascii=False) + "\n"


def check():
    text, table, problems = open(README, encoding="utf-8").read(), build(), []
    if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != dump(table):
        problems.append("the table on disk is not what the coded data gives: run build")
    specs = {s["id"]: s for s in table["specifications"]}
    if list(specs) != [f"C{i}" for i in range(1, 18)]:
        problems.append(f"section 2 lists {list(specs)}")
    # the support in section 2 against the coded rows: 001's measurement for the first four, 005's for the others
    coded = collections.Counter(r["row"].partition("|")[0] for r in tsv_rows(ADOPTION, FIELDS[:3]) if r["code"] == "supports")
    names = {"AGENTS.md": "C1", "Agent Skills": "C2", "MCP": "C3", "Agent Plugins": "C4"}
    with open(FIRST_FOUR, encoding="utf-8") as f:
        first = [line.rstrip("\n").split("\t") for line in f if line.startswith("V")]
    coded.update(names[r[1]] for r in first if r[2] in ("S", "P"))
    # 001 counts two more for Agent Plugins, which the standard lists and their own documentation does not mention
    listed = re.search(r"(\d+) support Agent Plugins \((\d+) by their own documentation\)", open(README_001, encoding="utf-8").read())
    if not listed or int(listed[2]) != coded["C4"]:
        problems.append(f"Agent Plugins: {coded['C4']} coded rows, question 001 says {listed and listed[0]}")
    else:
        coded["C4"] = int(listed[1])
    for key, spec in specs.items():
        if spec["agents"] != coded[key]:
            problems.append(f"{spec['name']}: section 2 says {spec['agents']} agents, the coded rows {coded[key]}")
    # section 2's table by item: how many specifications define it, and that "none" is where the data has none
    for item in table["items"]:
        row = re.search(rf"^\| \**{re.escape(item['id'].replace('-', ' ') if item['id'] in REQUIREMENTS else item['id'])}\** \| *\d* *\| ([^|]+) \| ?([^|]*)\|$", text, re.M)
        if item["id"] == "combination-law":
            row = re.search(r"^\| \*\*law of combination\*\* \| *\| ([^|]+) \| ?([^|]*)\|$", text, re.M)
        if not row:
            problems.append(f"{item['id']}: no row in section 2")
            continue
        listed = 0 if row[1].strip() == "none" else len(re.sub(r"\([^)]*\)", "", row[1]).split(","))
        if listed != len(item["defined_by"]):
            problems.append(f"{item['id']}: section 2 lists {listed}, the data {len(item['defined_by'])}")
        if len([x for x in row[2].split(",") if x.strip()]) != len(item["left_open_by"]):
            problems.append(f"{item['id']}: left open by {item['left_open_by']}, section 2 says {row[2].strip()}")
    if "In 1.1.0: hooks" not in text or "0 (1.1.0)" not in text:
        problems.append("section 2 no longer says that Agent Plugins' hooks are in the 1.1.0 draft only")
    pairs = sum(len(i["defined_by"]) for i in table["items"])
    print(f"{len(specs)} specifications, {len(table['items'])} items, {pairs} defined; with an adopted one: " + ", ".join(i["id"] for i in table["items"] if any(d["agents"] for d in i["defined_by"])))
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
