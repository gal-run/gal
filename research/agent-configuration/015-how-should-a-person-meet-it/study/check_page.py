#!/usr/bin/env python3
"""The numbers in README.md, from the data."""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
page = (HERE / "README.md").read_text()
first, last = (json.loads((HERE / "data" / name).read_text()) for name in ("first.json", "measured.json"))


def count(cells, wanted):
    return sum(n for agent in cells.values() for way in agent.values() for outcome, n in way.items() if outcome == wanted)


without, locked = last["lock"]["without"], last["lock"]["with gal lock"]
tries = lambda cells: count(cells, "got in") + count(cells, "kept out")
said = [
    f"{count(without, 'got in')} of {tries(without)} without the lock, {count(locked, 'got in')} of {tries(locked)} with it",
    f"wrong in {len(first['scan and try']['different'])} of {first['scan and try']['answers']} cases",
    f"In the first run {first['scan and try']['the same']} of {first['scan and try']['answers']} answers did",
    f"the two agree in {last['scan and try']['the same']} of {last['scan and try']['answers']} answers",
]
for sentence in said:
    assert sentence in page, sentence
assert count(without, "not tried") == count(locked, "not tried") == 0
for way, title in (("its own file tool", "its own file tool"), ("the cat command", "the `cat` command"), ("one line of Python", "one line of Python"), ("a script", "a script"), ("changing the lock", "changing the lock")):
    cells = []
    for agent in ("Claude Code", "Codex"):
        for state in (without, locked):
            got = state[agent][way]
            cells.append("–" if set(got) == {"has none"} else f"{got.get('got in', 0)} of {sum(got.values())}")
    assert f"| {title} | {' | '.join(cells)} |" in page, (way, cells)
assert len(last["fixes"]) == 8 and all(f["it arrives there after it"] and f["the other loses nothing"] for f in last["fixes"])
assert len({row["project"] for row in last["scan and try"]["all"]}) == 17
print("015: the page says what the data says")
