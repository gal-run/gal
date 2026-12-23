#!/usr/bin/env python3
"""Which instruction the agent followed, from question 010, as counts a program can show.

Question 010 gave one client the same small task with a project convention written in different places, and recorded whether the
reply kept it. This script takes three of its counts and checks them against the study's own summary and its paired comparisons.

  python3 scripts/followed.py build   write 010-configuration-effectiveness/data/followed-20261215.json
  python3 scripts/followed.py check   rebuild in memory and compare with the file

The study is one client, one model and one kind of convention (the name of a key in the reply). The closer of two files that disagree
was also the later one in the request, so it can't tell which of the two decided.

Standard library only. Run from research/agent-configuration.
"""
import hashlib
import json
import os
import sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "010-configuration-effectiveness", "data")
SUMMARY = os.path.join(DATA, "summary-20261215.json")
OUT = os.path.join(DATA, "followed-20261215.json")


def build():
    raw = open(SUMMARY, "rb").read()
    summary = json.loads(raw)
    arms = summary["arms"]
    kept = lambda arm: {"kept": arms[arm]["current"], "of": arms[arm]["n"]}
    # `nested` has the assigned convention in the closer file, `reverse` has it in the one at the root. So a reply that follows the
    # closer file keeps it in the first and gives the other key in the second.
    closer = arms["nested"]["current"] + arms["reverse"]["recognized"] - arms["reverse"]["current"]
    return {
        "question": "010",
        "observed_on": "2026-12-15",
        "source": "data/" + os.path.basename(SUMMARY),
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "agent": "openai-codex",
        "client": "Codex CLI 0.177.4",
        "note": "Counts of question 010 for one client. Written by scripts/followed.py; never edited by hand.",
        "closer_file": {"kept": closer, "of": arms["nested"]["n"] + arms["reverse"]["n"]},
        "written_down": kept("rule"),
        "not_written": kept("blank"),
        "in_a_skill_description": kept("skill"),
        "without_that_skill": {"kept": summary["contrasts"]["skill-blank"]["current"]["right"], "of": summary["contrasts"]["skill-blank"]["current"]["n"]},
    }


def dump(table):
    return json.dumps(table, indent=1, ensure_ascii=False) + "\n"


def check():
    table, problems = build(), []
    if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != dump(table):
        problems.append("the table on disk is not what the summary gives: run build")
    # What the study's text says: M44, M45 and M46 in its README.
    said = {"closer_file": (171, 171), "written_down": (86, 86), "not_written": (40, 86), "in_a_skill_description": (13, 31), "without_that_skill": (13, 31)}
    for key, (kept, of) in said.items():
        if table[key] != {"kept": kept, "of": of}:
            problems.append(f"{key}: the study says {kept} of {of}, the summary gives {table[key]}")
    pairs = json.load(open(SUMMARY, encoding="utf-8"))["contrasts"]
    if (pairs["nested-reverse"]["current"]["wins"], pairs["nested-reverse"]["current"]["n"]) != (85, 85):
        problems.append("the study says the closer file won in all 85 pairs")
    if (pairs["skill-blank"]["current"]["ties"], pairs["skill-blank"]["current"]["n"]) != (31, 31):
        problems.append("the study says a skill's description changed none of 31 pairs")
    print("; ".join(f"{key} {table[key]['kept']} of {table[key]['of']}" for key in said))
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
