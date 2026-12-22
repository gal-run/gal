#!/usr/bin/env python3
"""How the parts of agent configuration combine, from question 003, as one machine-readable table.

Question 003 coded, for each of 27 coding agents, what its documentation says happens when several parts of one kind apply
at once, in eight dimensions (M7), and answered that parts combine by a join or by a rank (section 3.2). This script turns
the two into a table a program can read: for each dimension and code, its law and whether a control holds under it when
someone else adds an item; for each agent, its code in every dimension and the detail the study kept.

  python3 scripts/compose.py build   write 003-how-do-the-parts-compose/data/compose-20261214.json
  python3 scripts/compose.py check   rebuild in memory, compare with the file and with sections 2 and 3.2, print the tallies

`holds` is section 3.3's condition, and only that: "yes" under a join, "no" under an order or under replacement, "top scope"
where only the highest scope that sets it is safe, and null where the study gives no answer: text for the model, a rule the
documentation does not state, a hook chain, managed settings with exceptions, and two definitions kept side by side.

`stated` is set where the documentation states the rule for one part only ("for MCP servers only"): a reader must not take it
for the agent's rule in general.

Documentation is not behaviour (section 3.4): nothing was run. Standard library only. Run from research/agent-configuration.
"""
import collections
import hashlib
import json
import os
import re
import sys

from registry import tsv_rows

HERE = os.path.dirname(os.path.abspath(__file__))
QUESTION = os.path.join(HERE, "..", "003-how-do-the-parts-compose")
CODED = os.path.join(QUESTION, "data", "composition-coded-20261214.tsv")
README = os.path.join(QUESTION, "README.md")
REGISTRY = os.path.join(HERE, "..", "001-what-is-it-called", "data", "registry-20261210.json")  # the agents' names
OUT = os.path.join(QUESTION, "data", "compose-20261214.json")

# dimension -> (002's kinds it concerns, from the codebook; {code: (law, holds, the word in section 2's table)}).
DIMENSIONS = {
    "instruction-load": (["instruction-file", "scoped-rule"], {
        "concatenated": ("text", None, "all"), "one-wins": ("text", None, "one")}),
    "instruction-conflict": (["instruction-file", "scoped-rule"], {
        "model-settles": ("text", None, "model"), "position": ("text", None, "position"), "stated-precedence": ("text", None, "stated")}),
    "settings-precedence": (["settings-file"], {
        "ordered": ("rank", "top scope", "order"), "partial": ("rank", "top scope", "pair")}),
    "list-merge": (["settings-file", "permission", "tool-selection", "mcp-server"], {
        "merged": ("join", "yes", "merged"), "replaced": ("rank", "no", "replaced")}),
    "permission-conflict": (["permission"], {
        "deny-wins": ("join", "yes", "deny wins"), "ordered-match": ("order", "no", "match order")}),
    "managed-precedence": (["managed-policy"], {
        "absolute": ("rank", "top scope", "absolute"), "with-exceptions": ("rank", None, "exceptions")}),
    "hook-combination": (["hook"], {
        "all-run-any-blocks": ("join", "yes", "any blocks"), "all-run": (None, None, "all run"), "chain": ("chain", None, "chain")}),
    "name-collision": (["skill", "command", "subagent", "mcp-server", "plugin"], {
        "scope-precedence": ("rank", "top scope", "scope"), "error-or-both": (None, None, "both")}),
}
SILENT = "not-documented"
NARROW = re.compile(r"\bstated ((?:for|against) [^;(]+)")   # how the coded file's note says that a rule covers one part only


def build():
    with open(REGISTRY, encoding="utf-8") as f:
        agents = {a["ref"]: {"id": a["id"], "name": a["name"], "rules": {}, "not_documented": [], "without": []} for a in json.load(f)["agents"]}
    for row in tsv_rows(CODED):
        ref, _, dimension = row["row"].partition("|")
        code, agent = row["code"], agents[ref]
        if code == SILENT:
            agent["not_documented"].append(dimension)
        elif code.startswith("no-"):
            agent["without"].append(dimension)
        else:
            detail, narrow = row["detail"], NARROW.search(row["note"])
            agent["rules"][dimension] = {"code": code, "detail": None if detail in ("", "-") else detail, "stated": narrow and narrow.group(1).strip()}
    return {
        "question": "003",
        "documentation_read": "2026-12-14",
        "source": "data/" + os.path.basename(CODED),
        "source_sha256": hashlib.sha256(open(CODED, "rb").read()).hexdigest(),
        "note": "Laws are question 003's construction (section 3.2). What agents document, not what they do: nothing was run. Written by scripts/compose.py; never edited by hand.",
        "dimensions": [
            {"id": d, "kinds": kinds, "codes": [{"code": c, "law": law, "holds": holds} for c, (law, holds, _) in codes.items()]}
            for d, (kinds, codes) in DIMENSIONS.items()
        ],
        "agents": list(agents.values()),
    }


def dump(table):
    return json.dumps(table, indent=1, ensure_ascii=False) + "\n"


def readme_table(text):
    """Section 2's table: agent -> the words of its eight cells, without the bold and italic marks."""
    rows = re.findall(r"^\| (V\d+) \| [^|]+ \|(.+)\|$", text, re.M)
    return {ref: [cell.strip().strip("*") for cell in cells.split("|")] for ref, cells in rows}


def check():
    text, table, problems = open(README, encoding="utf-8").read(), build(), []
    if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != dump(table):
        problems.append("the table on disk is not what the coded data gives: run build")
    stated, order = readme_table(text), list(DIMENSIONS)
    for ref, agent in zip((f"V{i}" for i in range(1, 28)), table["agents"], strict=True):
        cells = []
        for d in order:
            rule = agent["rules"].get(d)
            cells.append(DIMENSIONS[d][1][rule["code"]][2] if rule else "·" if d in agent["not_documented"] else "none")
        if stated.get(ref) != cells:
            problems.append(f"{agent['id']}: {cells}, section 2 says {stated.get(ref)}")
    # section 2 marks the laws: bold for a join, italic for a rule under which an added item can loosen the outcome
    for d, (_, codes) in DIMENSIONS.items():
        for code, (law, holds, word) in codes.items():
            bold, italic = f"**{word}**" in text, re.search(rf"(?<!\*)\*{word}\*(?!\*)", text) is not None
            if (holds == "yes") != bold or (holds == "no") != italic:
                problems.append(f"{d}, {code}: holds {holds}, but section 2 marks it bold={bold} italic={italic}")
    tally = {d: collections.Counter(a["rules"][d]["code"] for a in table["agents"] if d in a["rules"]) for d in order}
    for sentence, found in (
        (r"\*\*(\d+) say the strictest decision wins\*\*", tally["permission-conflict"]["deny-wins"]),
        (r"\*\*(\d+) let an order decide\.\*\*", tally["permission-conflict"]["ordered-match"]),
        (r"several scopes, (\d+) agents combine the lists", tally["list-merge"]["merged"]),
        (r"\| join \((\d+)\), unstated \(\d+\), chain", tally["hook-combination"]["all-run-any-blocks"]),
    ):
        said = re.search(sentence, text)
        if not said or int(said.group(1)) != found:
            problems.append(f"{sentence}: the data gives {found}")
    rules = sum(len(a["rules"]) for a in table["agents"])
    print(f"{len(table['agents'])} agents, {len(order)} dimensions: {rules} documented rules, "
          f"{sum(len(a['not_documented']) for a in table['agents'])} not documented, {sum(len(a['without']) for a in table['agents'])} without the mechanism")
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
