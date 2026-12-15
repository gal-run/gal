"""Post hoc accounting for joint outcomes. No causal or mediation assumptions."""
from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[1]/"data"
DEST = "transitions-20261215.json"
STATES = ["neither", "key_only", "test_only", "both"]


def code(trial, key):
    return int(trial["convention"] == key) + 2*int(trial["test"]["admitted"])


def count(pairs):
    # Rows are the first arm, columns are the second. Bit zero denotes the key.
    table = [[0]*4 for _ in range(4)]
    same = [[0]*4 for _ in range(4)]
    for a, b, matching in pairs:
        table[a][b] += 1
        same[a][b] += int(matching)
    def detail(matrix, gain):
        def cell(j):
            return matrix[3][j] if gain else matrix[j][3]
        return {"key_change_only": cell(2), "test_change_only": cell(1), "both_change": cell(0)}
    return dict(table=table, matching_edits=same, wins=detail(table, True), losses=detail(table, False),
                same_edit_wins=detail(same, True), same_edit_losses=detail(same, False))


def controls():
    pairs = [(i, j, False) for i, j in product(range(4), repeat=2)]
    panel = count(pairs + [(3, 2, True), (1, 3, False), (3, 0, False)])
    assert panel["wins"] == dict(key_change_only=2, test_change_only=1, both_change=2)
    assert panel["losses"] == dict(key_change_only=1, test_change_only=2, both_change=1)
    assert sum(panel["same_edit_wins"].values()) == 1 and not any(panel["same_edit_losses"].values())
    assert count([])["table"] == [[0]*4 for _ in range(4)]


def result(root=DATA, data=DATA):
    m = json.loads((data/"manifest-20261215.json").read_text())
    keys = {s["task"]: s["target"] for s in m["rows"]}
    report = json.loads((root/"summary-20261215.json").read_text())
    rows = defaultdict(dict)
    for part in "ab":
        for t in map(json.loads, (root/f"issues-{part}-20261215.jsonl").read_text().splitlines()):
            assert t["arm"] not in rows[t["task"]]
            rows[t["task"]][t["arm"]] = t
    outputs = {}
    for label, section in report["contrasts"].items():
        left, right = label.split("-")
        inputs = []
        for task, entry in rows.items():
            if {left, right} <= entry.keys():
                a, b = entry[left], entry[right]
                u, v = a["candidate"]["binding"], b["candidate"]["binding"]
                inputs.append((code(a, keys[task]), code(b, keys[task]), u is not None and u == v))
        out = count(inputs)
        assert len(inputs) == section["n"]
        assert sum(map(sum, out["matching_edits"])) == section["identical_patch"]
        assert sum(out["wins"].values()) == section["delivered"]["wins"]
        assert sum(out["losses"].values()) == section["delivered"]["losses"]
        for name, success in (("passed", {2, 3}), ("current", {1, 3}), ("delivered", {3})):
            for orientation in ("left", "right"):
                matrix = out["table"]
                margins = matrix if orientation == "left" else list(zip(*matrix))
                assert sum(sum(margins[i]) for i in success) == section[name][orientation]
        outputs[label] = out
    return dict(states=STATES, contrasts=outputs)


if __name__ == "__main__":
    assert __debug__
    controls()
    report = result()
    p = DATA/DEST
    if sys.argv[1:] == ["write"]:
        with p.open("x") as f:
            print(json.dumps(report, indent=2, sort_keys=True), file=f)
    assert report == json.loads(p.read_text())
    print("Matched all three endpoint margins and joint transitions in", len(report["contrasts"]), "comparisons.")
