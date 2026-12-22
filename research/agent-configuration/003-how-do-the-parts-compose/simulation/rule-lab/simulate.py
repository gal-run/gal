#!/usr/bin/env python3
"""Run the rules that question 003 found in the documentation, and write what "Rule lab" draws.

  python3 simulate.py build    write runs-20261214.json
  python3 simulate.py check    fail if the file is not what the study's table and this model give

The model. One command is denied by one rule. Someone else then adds ten rules, one after another, and each of them allows the same command. Every rule
sits at a random place in the agent's list. After each added rule the agent decides by the way its documentation describes:

  strictest   (code deny-wins, 12 agents)       any deny blocks, wherever it sits: `denyWins` in formal/Composition.lean
  order       (code ordered-match, 5 agents)    one end of the list decides: the first match, the last match or the highest priority. The place is drawn
                                                as the distance from the end that decides, so the three are the same rule here: `firstMatch` in the same file.

The other ten agents have no answer to simulate: the documentation of seven does not say, and three have no such rules.

Every agent on screen gets the same deny and the same ten added rules, so the picture shows the documented rules and nothing about a particular agent. That
one run is not typical by itself: it is the first of the 10,000 in which the fourth added rule undoes the deny under an order, so that the change can be
seen. The share that matters is counted over all 10,000.

What this is not: no agent was run, and real rules are not added at random places. An order is safe for whoever holds its deciding end. The run shows what
an order allows, not how often it happens. Standard library only.
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE.parents[1] / "data" / "compose-20261214.json"
OUT = HERE / "runs-20261214.json"
SEED, ADDED, RUNS, SHOWN = 20261214, 10, 10_000, 4
LAW = {"deny-wins": "strictest", "ordered-match": "order"}


def blocked(law: str, rules: list[tuple[float, str]]) -> bool:
    """Is the command blocked? `rules` are (distance from the end that decides, "deny" or "allow"), and all of them match."""
    if law == "strictest":
        return any(decision == "deny" for _, decision in rules)
    return min(rules)[1] == "deny"


def run(rng: random.Random, law: str) -> tuple[list[float], list[bool]]:
    """The places of the deny and of the ten added rules, and whether the command is still blocked after 0, 1, ... 10 of them."""
    places = [rng.random() for _ in range(ADDED + 1)]
    rules = [(place, "allow" if i else "deny") for i, place in enumerate(places)]
    return places, [blocked(law, rules[: n + 1]) for n in range(ADDED + 1)]


def build() -> dict:
    many, shown = {}, None
    for law in LAW.values():                                      # the same 10,000 lists of rules under both
        rng, lost = random.Random(SEED), []
        for _ in range(RUNS):
            places, holds = run(rng, law)
            lost.append(holds.index(False) if False in holds else 0)                                       # 0: the deny held to the end
            if law == "order" and lost[-1] == SHOWN and shown is None:
                shown = places
        gone = Counter(lost)
        many[law] = {"hold": [RUNS - sum(gone[k] for k in range(1, n + 1)) for n in range(ADDED + 1)], "lost_at": "".join("-123456789X"[n] for n in lost)}
    rules, agents = [(place, "allow" if i else "deny") for i, place in enumerate(shown)], []
    for agent in json.loads(TABLE.read_text(encoding="utf-8"))["agents"]:
        code = agent["rules"].get("permission-conflict", {}).get("code")
        law = LAW[code] if code else "silent" if "permission-conflict" in agent["not_documented"] else "none"
        agents.append({"name": agent["name"], "law": law, "holds": [blocked(law, rules[: n + 1]) for n in range(ADDED + 1)] if code else []})
    return {"seed": SEED, "added": ADDED, "runs": RUNS, "places": [round(p, 4) for p in shown], "agents": agents, "many": many}


def problems(data: dict) -> list[str]:
    """The model must agree with what is known without running it."""
    out, laws = [], Counter(a["law"] for a in data["agents"])
    if laws != {"strictest": 12, "order": 5, "silent": 7, "none": 3}:
        out.append(f"the study counts 12, 5, 7 and 3 agents; the data gives {dict(laws)}")
    if data["many"]["strictest"]["hold"] != [RUNS] * (ADDED + 1) or not all(all(a["holds"]) for a in data["agents"] if a["law"] == "strictest"):
        out.append("a deny was undone under the strictest rule, which deny_holds in formal/Composition.lean proves cannot happen")
    for n, held in enumerate(data["many"]["order"]["hold"]):
        exact, spread = RUNS / (n + 1), (RUNS * (1 / (n + 1)) * (n / (n + 1))) ** 0.5
        if abs(held - exact) > 4 * spread:                       # the deny is the nearest of n + 1 places with chance 1 / (n + 1)
            out.append(f"after {n} added rules {held} runs hold; the exact share gives {exact:.0f}")
    return out


def main() -> int:
    if sys.argv[1:] not in (["build"], ["check"]):
        print(__doc__)
        return 2
    data = build()
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
    if sys.argv[1] == "build":
        OUT.write_text(text, encoding="utf-8")
    wrong = problems(data) + ([] if OUT.exists() and OUT.read_text(encoding="utf-8") == text else ["runs-20261214.json is not what the model gives: run build"])
    held = sum(a["holds"][-1] for a in data["agents"] if a["law"] == "order")
    print(f"after {ADDED} added rules: strictest {data['many']['strictest']['hold'][-1]} of {RUNS} runs hold, order {data['many']['order']['hold'][-1]}; "
          f"in the run on screen 12 of 12 agents and {held} of 5")
    for w in wrong:
        print("PROBLEM:", w)
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
