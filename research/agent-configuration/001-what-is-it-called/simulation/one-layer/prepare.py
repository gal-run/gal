#!/usr/bin/env python3
"""Turn question 001's measurements of the 27 agents into the data file of simulation "27 agents, one layer".

One record per agent, in the order of sources.md (V1 to V27): its name, the instruction files and the settings files
its documentation names as its own (M5, data/agent-files-coded-20261210.tsv), and which of the four open standards it
supports (M4: on the standard's own list or described in its documentation, as in section 2.6 of the README). It also
carries every count a caption quotes. Nothing else in the video is data.

Usage (from research/agent-configuration):
  python3 001-what-is-it-called/simulation/one-layer/prepare.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data"
OUT = HERE / "agents-20261210.json"
STANDARDS = ["AGENTS.md", "Agent Skills", "MCP", "Agent Plugins"]
FORMATS = {"json": "JSON", "jsonc": "JSON", "toml": "TOML", "yaml": "YAML", "yml": "YAML"}


def rows(name: str) -> list[list[str]]:
    """The data rows of a coded TSV, without its notes (comment lines) and its column header."""
    lines = (DATA / name).read_text(encoding="utf-8").splitlines()
    return [ln.split("\t") for ln in lines if ln and not ln.startswith(("#", "agent\t"))]


def main() -> int:
    files: dict[str, dict[str, list[str]]] = {}
    for agent, kind, file, _ in rows("agent-files-coded-20261210.tsv"):
        files.setdefault(agent, {"instruction": [], "settings": []})
        if file != "none":
            files[agent][kind].append(file)
    documented = {(a, s) for a, s, code, _ in rows("standard-adoption-coded-20261210.tsv") if code in ("S", "P")}
    lists = json.load(open(DATA / "standard-adoption-20261210.json", encoding="utf-8"))["standards"]
    listed = {(a, s) for s in STANDARDS for a, names in lists[s]["agents_on_list"].items() if names}
    agents = []
    for key in sorted(files, key=lambda k: int(k.split()[0][1:])):
        own = files[key]
        agents.append({"id": key.split()[0], "name": key.split(" ", 1)[1], "instruction": own["instruction"],
                       "settings": own["settings"],
                       "standards": [s for s in STANDARDS if (key, s) in documented or (key, s) in listed]})
    instr = [a["instruction"] for a in agents]
    settings = [f for a in agents for f in a["settings"]]
    out = {
        "source": "001-what-is-it-called/data: agent-files-coded-20261210.tsv, standard-adoption-coded-20261210.tsv "
                  "and standard-adoption-20261210.json",
        "agents_total": len(agents),
        "own_instruction_file": sum(1 for x in instr if x and x != ["AGENTS.md"]),
        "agents_md_only": sum(1 for x in instr if x == ["AGENTS.md"]),
        "no_instruction_file": sum(1 for x in instr if not x),
        "settings_named": sum(1 for a in agents if a["settings"]),
        "settings_formats": dict(Counter(FORMATS[f.rsplit(".", 1)[-1]] for f in settings)),
        "supporting": {s: sum(s in a["standards"] for a in agents) for s in STANDARDS},
        "agents": agents,
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print({k: v for k, v in out.items() if k != "agents"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
