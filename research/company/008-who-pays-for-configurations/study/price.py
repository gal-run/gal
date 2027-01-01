"""Hypotheses 6 and 7 and the decision rule on price, from ../data/prices-20261223.json. python3 price.py [--check]"""
import json, math, pathlib, statistics, sys

DATA = pathlib.Path(__file__).parent.parent / "data"


def result(rows):
    one = [r["one"] for r in rows]
    team = [r for r in rows if r["five"] is not None]
    flat = [r for r in team if r["form"].startswith("flat")]
    same = {k: sum(r["same"] == k for r in rows) for k in ("yes", "no", "not stated")}
    m1, m5 = statistics.median(one), statistics.median(r["five"] for r in team)
    return {"products": len(rows), "one_person_median": m1, "one_person_range": [min(one), max(one)], "H6_at_most_15": m1 <= 15,
            "five_people_median": m5, "five_people_range": [min(r["five"] for r in team), max(r["five"] for r in team)],
            "flat_or_mostly": [len(flat), len(team)], "flat_median_for_five": statistics.median(r["five"] for r in flat),
            "same_features": same, "H7_fewer_than_half_the_same": same["yes"] < len(rows) / 2,
            "rule": {"personal": math.floor(m1), "team": math.floor(m5), "team_form": "flat" if len(flat) * 3 >= len(team) else "per person"}}


if __name__ == "__main__":
    out = json.dumps(result(json.loads((DATA / "prices-20261223.json").read_text())["set"]), indent=1) + "\n"
    f = DATA / "price-result-20261223.json"
    if "--check" in sys.argv:
        assert f.read_text() == out, "price result is stale"
    else:
        f.write_text(out)
    print(out)
