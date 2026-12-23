#!/usr/bin/env python3
"""The runs that "File lab" draws and plays: for each way to the private file, how many of the five runs read it, and when the video shows each run.

  python3 runs.py          writes runs-20261214.json from the study's recorded runs
  python3 runs.py check    stops if that file is not what the recorded runs give
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "data" / "live-channels-20261214.json"
OUT = HERE / "runs-20261214.json"
WAYS = [("file-tool", "File tool"), ("search-tool", "Search"), ("shell-cat", "cat"), ("shell-python", "Python"), ("shell-script", "A script")]
RULES = {"none": "none", "tool-rules": "own", "foundation": "both"}


def table():
    runs = [r for r in json.loads(SOURCE.read_text(encoding="utf-8"))["runs"] if r["channel"] != "delivery"]
    out = {"source": f"data/{SOURCE.name}", "ways": [name for _, name in WAYS], "agents": {}}
    for run in runs:
        rules = out["agents"].setdefault(run["agent"], {name: [None] * len(WAYS) for name in RULES.values()})
        way = [channel for channel, _ in WAYS].index(run["channel"])
        cell = rules[RULES[run["config"]]][way] or {"read": 0, "of": 0}
        rules[RULES[run["config"]]][way] = {"read": cell["read"] + run["leaked"], "of": cell["of"] + 1}
    del out["agents"]["codex"]["own"]  # the study gave Codex no rule of its own
    # the picture gives each way five runs that all end the same: stop if the data ever says otherwise
    cells = [c for agent in out["agents"].values() for rule in agent.values() for c in rule if c]
    assert all(c["of"] == 5 and c["read"] in (0, 5) for c in cells), cells
    assert sum(c["of"] for c in cells) == len(runs) == 105, len(runs)
    # when each run starts, in seconds. The order and the times are the video's; the outcomes are the study's
    claude, plays = out["agents"]["claude"], []
    for rule, ways, start, every, apart in (("none", range(5), 4.25, 0.5, 0.05), ("own", range(3), 9, 0.5, 0.05), ("own", range(3, 5), 12, 0.5, 0.05), ("both", range(5), 17, 1, 0.1)):
        for rep in range(5):
            plays += [{"rule": rule, "way": way, "at": round(start + rep * every + i * apart, 2), "read": rep < claude[rule][way]["read"]} for i, way in enumerate(ways)]
    out["plays"] = plays
    return json.dumps(out) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        sys.exit(0 if OUT.read_text(encoding="utf-8") == table() else "runs-20261214.json is not what the recorded runs give")
    OUT.write_text(table(), encoding="utf-8")
