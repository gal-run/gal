#!/usr/bin/env python3
"""What "Line lab" draws and plays: for each of the 27 agents of question 004, whether it takes a line of advice and a lock that were written for another agent.

  python3 lines.py          writes lines-20261214.json from the study's coded table
  python3 lines.py check    stops if that file is not what the table gives
"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "004-what-is-portable" / "data" / "portability-coded-20261214.tsv"
OUT = HERE / "lines-20261214.json"
TAKES = {"reads": 2, "reads-with-limits": 1}          # every other code means that the agent doesn't take the file as it is
ADVICE, LOCK, START, EVERY = 20.3, 24.3, "V1", 0.1    # when each wave starts, in seconds; Claude Code, for which the lock was written; the time between two agents


def table():
    rows = csv.DictReader(SOURCE.open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)
    code = {tuple(r["row"].split("|")): r["code"] for r in rows}
    agents = sorted({v for v, _ in code}, key=lambda v: int(v[1:]))
    out = [{"advice": TAKES.get(code[v, "agents-md"], 0), "lock": None if v == START else TAKES.get(code[v, "hook-format"], 0)} for v in agents]
    assert code[START, "hook-format"] == "own-format" and len(out) == 27
    for i, a in enumerate(out):                       # the order and the times are the video's
        a["advice_at"], a["lock_at"] = round(ADVICE + i * EVERY, 2), round(LOCK + i * EVERY, 2)
    others = [a for a in out if a["lock"] is not None]
    count = {"agents": len(out), "advice": sum(a["advice"] > 0 for a in out), "others": len(others), "lock": sum(a["lock"] > 0 for a in others)}
    return json.dumps({"source": f"004-what-is-portable/data/{SOURCE.name}", "count": count, "agents": out}) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        sys.exit(0 if OUT.read_text(encoding="utf-8") == table() else "lines-20261214.json is not what the study's table gives")
    OUT.write_text(table(), encoding="utf-8")
