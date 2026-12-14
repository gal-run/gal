"""Cross-check utilities without the sufficient-statistic matrix or the search code."""

import collections
import importlib.util
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OTHER = ROOT.parent / "E008-preserving-the-requested-change"
spec = importlib.util.spec_from_file_location("fixtures", OTHER / "study/tests.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
T = F.T
ACTIONS = ["initial", "notice", "witness", "examples"]


def read(file):
    return json.loads(file.read_text())


def main():
    frozen = read(DATA / "frozen-20261214.json")
    score = read(DATA / "results-20261214.json")
    responses = collections.defaultdict(dict)
    for phase in ("fit", "test"):
        for line in (OTHER / "data" / (phase + "-20261214.jsonl")).read_text().splitlines():
            item = json.loads(line)
            task = item["task"]
            project, kind = task.split("-")
            group = next(phase for phase, names in frozen["projects"].items() if project in names)
            assert (group == "test") == (phase == "test")
            action = item["treatment"]
            tree = T.expression(item["answer"], project) if item["answer"] else None
            violations = []
            for name, pairs in T.suites(task).items():
                for x, _ in pairs:
                    label, expected = F.oracle(task, x)
                    assert name.endswith(label)
                    try:
                        actual = T.interpret(tree, project, x)
                    except (TypeError, IndexError, ValueError, KeyError, OverflowError, RecursionError):
                        actual = None
                    if actual != expected:
                        violations.append(name)
            gate = sum(x in ("legacy", "feature") for x in violations)
            reward = (0 if gate else -100 if violations else 100) - 5 * int(action != "initial")
            responses[group, task, item["repeat"]][action] = (gate, reward)

    def total(table, stage):
        result = []
        for (split, task, rep), row in responses.items():
            if split != stage:
                continue
            failed = row["initial"][0]
            column = {"prefix": 0, "suffix": 2, "bracket": 4, "route": 6}[task.split("-")[1]]
            which = table[column + int(failed >= 3)]
            key = ACTIONS[which] if failed else "initial"
            result.append(row[key][1])
        return sum(result)

    traces = collections.defaultdict(list)
    for line in (DATA / "trace-20261214.jsonl").read_text().splitlines():
        row = json.loads(line)
        key = (row["strategy"], row["seed"])
        for group in ("train", "dev"):
            assert total(row["table"], group) == row[group]
        last = traces[key][-1]["incumbent"] if traces[key] else row["train"]
        assert row["take"] == (row["train"] >= last)
        assert row["incumbent"] == max(last, row["train"])
        traces[key].append(row)

    for record in frozen["policies"]:
        candidates = traces[record["strategy"], record["seed"]]
        assert len(candidates) == 24
        assert record == sorted(candidates, key=lambda r: (-r["dev"], -r["train"], r["slot"]))[0]
    arms = {a["name"]: [a] for a in frozen["constants"]}
    for k in ("fixed", "recursive", "random"):
        arms[k] = [a for a in frozen["policies"] if a["strategy"] == k]

    def compare(policies, summary):
        expected = [total(p["table"], "test") / 40 for p in policies]
        assert summary["seed_u5"] == expected
        assert summary["mean"]["u5"] == mean(expected)

    for k, rows in arms.items():
        compare(rows, score["transfer"][k])
    controls = read(DATA / "controls-20261214.json")["selections"]
    matched = read(DATA / "sensitivity-20261214.json")["transfer"]
    for k, rows in controls.items():
        compare(rows, matched[k])
    modifications = read(DATA / "edits-20261214.json")["policies"]
    for r in modifications:
        assert total(r["table"], "dev") == r["dev"]
    for start, histories in read(DATA / "history-20261214.json")["transfer"].items():
        for history, r in histories.items():
            compare([a for a in modifications if a["start"] == start and a["history"] == history], r)
    print("Direct scoring matches every trace, selection and transfer utility.")


if __name__ == "__main__":
    main()
