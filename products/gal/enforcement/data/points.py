#!/usr/bin/env python3
"""Writes points.json, the points of the study's 27 agents, from the study's own data and code (questions 001, E004, E006).

  python3 -I data/points.py > data/points.json     # regenerate
  python3 -I data/points.py corpus                 # E003's rules as (object, settles), for the test against E006's table
"""
import json
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parents[4] / "research" / "agent-configuration"
sys.path.insert(0, str(STUDY / "scripts"))
import code_points  # noqa: E402
import place_rules  # noqa: E402


def main():
    if sys.argv[1:] == ["corpus"]:
        json.dump([[group, rule["object"], rule["settles"]] for group, rule in place_rules.corpus()], sys.stdout)
        return
    registry = json.loads((STUDY / "001-what-is-it-called/data/registry-20261210.json").read_text(encoding="utf-8"))
    points = place_rules.agents()
    lifted = {}
    for line in place_rules.data("E006", "caps-default").read_text(encoding="utf-8").splitlines():
        cells = line.split("\t")
        if not line.startswith("#") and cells[0] != "agent" and cells[3] != "not documented":
            lifted[cells[0]] = cells[3]
    out = [{"ref": a["ref"], "id": a["id"], "name": a["name"], "points": sorted(points[a["ref"]]),
            "cap_lifted_by": lifted.get(a["ref"])} for a in registry["agents"]]
    print("[\n" + ",\n".join(json.dumps(a) for a in out) + "\n]")


if __name__ == "__main__":
    main()
