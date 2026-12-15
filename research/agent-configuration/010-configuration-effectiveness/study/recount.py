"""Independent extraction of all model endpoints, resource totals and paired sensitivities.

Read the schedule and receipts directly. Compute resampling masses by convolution,
without calling the measurement, packing or analysis libraries.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
import json
from math import lcm
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[1]/"data"


def read(path):
    return list(map(json.loads, path.read_text().splitlines()))


def endpoints(t, spec, role="test"):
    accepted = t["convention"] == spec["target"]
    score = t[role]
    c = t["candidate"]
    passed = (c["binding"] is not None and c["code"] == "valid"
              and score["binding"] == c["binding"] and score["checks"] == spec["checks"]
              and score.get("exit") == 0 and score["state"] == "pass"
              and len(score["outcomes"]) == sum(spec["counts"]) and len(score["outcomes"]) > 0
              and not set(score["outcomes"]) - {"passed"})
    assert passed == score["admitted"]
    return {"current": int(accepted), "passed": int(passed), "delivered": int(accepted and passed)}


def percentiles(freq, n):
    # Pool integer numerator and denominator histograms before computing quantiles.
    values = Counter()
    for (a, b), count in freq.items():
        values[Fraction(a, b)] += count
    assert values.total() == n**n
    result = []
    for q in [1, 39]:
        remain = (n**n*q+39)//40
        for value, weight in sorted(values.items()):
            remain -= weight
            if remain <= 0:
                result.append(round(float(value), 8))
                break
    return result


@lru_cache(None)
def uncertainty(inputs):
    n = len(inputs)
    common = lcm(*(size for net, size in inputs))
    balanced = [(net*(common//size), common) for net, size in inputs]
    def measure(effects):
        full = sum(x for x, _ in effects)
        spread = Counter({(0, 0): 1})
        flips = Counter({0: 1})
        for v, _ in effects:
            new = Counter()
            for x, w in flips.items():
                new[x+v] += w
                new[x-v] += w
            flips = new
        choices = Counter(effects)
        for _ in range(n):
            new = Counter()
            for (a, total), w in spread.items():
                for (net, size), freq in choices.items():
                    new[a+net, total+size] += w*freq
            spread = new
        assert flips.total() == 2**n
        return dict(extreme=sum(k for x, k in flips.items() if abs(x) >= abs(full)),
                    bootstrap=percentiles(spread, n), delta=round(full/sum(sz for _, sz in effects), 8))
    return {"issue": measure(inputs), "equal": measure(balanced)}


def recount(root):
    assert __debug__
    planned = json.loads((DATA/"manifest-20261215.json").read_text())["rows"]
    specs = {s["task"]: s for s in planned}
    trials = sum((read(root/("issues-"+part+"-20261215.jsonl")) for part in "ab"), [])
    report = json.loads((root/"summary-20261215.json").read_text())
    grouped = defaultdict(dict)
    altered = []
    ordered = [(r["task"], a) for r in planned for a in r["order"]]
    for t in trials:
        task, arm = t["task"], t["arm"]
        assert not grouped[task].get(arm) and ordered[t["index"]] == (task, arm)
        grouped[task][arm] = endpoints(t, specs[task])
        endpoints(t, specs[task], "repeat")
        if any(v != t["repeat"][k] for k, v in t["test"].items() if k != "seconds"):
            altered.append(t["index"])
    assert altered == report["replay_disagreements"]
    assert len(trials) == report["overall"]["n"] and len(grouped) == report["issues"]
    assert len(ordered) == 824 and len(trials) == 754
    assert [(t["task"],t["arm"]) for t in trials] == ordered[:754]
    assert [t["index"] for t in trials] == list(range(754))
    assert len(grouped) == 86 and Counter(map(len, grouped.values())) == Counter({7:55,12:30,9:1})
    for name in report["arms"]:
        for reserved in (False, True):
            include = [r for r in trials if r["arm"] == name and
                       (not reserved or "skill" in specs[r["task"]]["order"])]
            result = report["transfer" if reserved else "arms"][name]
            assert result["n"] == len(include)
            for field in ("current", "passed", "delivered"):
                assert result[field] == sum(grouped[t["task"]][name][field] for t in include)
            for token, count in result["usage"].items():
                assert count == sum(t["usage"][token] for t in include)
            assert result["client_ms"] == sum(round(t["seconds"]*1000) for t in include)
    for label, section in report["contrasts"].items():
        a, b = label.split("-")
        for key in ("current", "passed", "delivered"):
            diff = defaultdict(list)
            for task, outcomes in grouped.items():
                if {a, b} <= outcomes.keys():
                    diff[specs[task]["repo"]].append(outcomes[a][key]-outcomes[b][key])
            all_d = [x for values in diff.values() for x in values]
            r = section[key]
            assert len(all_d) == r["n"] == section["n"]
            assert [all_d.count(x) for x in (1, -1, 0)] == [r["wins"], r["losses"], r["ties"]]
            if not all_d:
                continue
            check = uncertainty(tuple(sorted((sum(u), len(u)) for u in diff.values())))
            assert r["sensitivity"]["flips"] == 2**len(diff)
            assert r["sensitivity"]["draws"] == len(diff)**len(diff)
            for mix in check:
                assert r["sensitivity"][mix] == check[mix]
            for repo, terms in diff.items():
                sub = r["groups"][repo]
                assert sub["n"] == len(terms) and sub["delta"] == round(sum(terms)/len(terms), 8)
                rest = [x for other, x in diff.items() if other != repo]
                if rest:
                    denom = sum(map(len, rest))
                    assert sub["omit_issue"] == round(sum(map(sum, rest))/denom, 8)
                    assert abs(sub["omit_equal"] - sum(sum(v)/len(v) for v in rest)/len(rest)) <= 0.0000000051
    print("Recounted", len(trials), "trials and", len(report["contrasts"])*3,
          "paired effects, sign checks and exact resampling distributions.")


if __name__ == "__main__":
    recount(Path(sys.argv[1]) if len(sys.argv) > 1 else DATA)
