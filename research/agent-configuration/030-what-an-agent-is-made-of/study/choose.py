"""Applies the rule of AMENDMENT-1.md to data/cases.json and data/speed.json: python3 study/choose.py. It writes data/choice.json."""
import json
import pathlib

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
# How many forms somebody has to be able to read, to read both the rules and what happened.
FORMS = {"one file": 1, "two files, one form": 1, "two files, lines": 2, "two files, ATIF": 2}
READER = {"one file": "gal_ms", "two files, one form": "gal_ms", "two files, lines": "lines_ms", "two files, ATIF": "atif_ms"}
MUST = ["E1", "E3", "C1"]


def main():
    cases = json.loads((DATA / "cases.json").read_text())
    row = next(r for r in json.loads((DATA / "speed.json").read_text())["rows"] if r["steps"] == 10_000)
    # A step reads only what is new, in every form. What is measured for it is the product, which has the form of GAL.
    cases["U1"] = {way: {"passes": row["step_ms"] < 10, "what": f"{row['step_ms']} ms for a step after 10,000"} for way in FORMS}
    cases["E3"] = {way: {"passes": row[key] < 10, "what": f"{row[key]} ms to read 10,000 steps"} for way, key in READER.items()}
    passed = lambda way, without=("U14",): [c for c in cases if c not in without and cases[c][way]["passes"]]
    # One file changes a rule (U5), loses a step of somebody (U4) and shows something private (U8).
    out = {way: [c for c in ("U4", "U5", "U8", *MUST) if not cases[c][way]["passes"]] for way in FORMS}
    left = [way for way in FORMS if not out[way]]
    best = min(left, key=lambda way: (-len(passed(way)), FORMS[way]))
    result = {
        "cases": len(cases) - 1,
        "ways": {way: {"passes": len(passed(way)), "fails": [c for c in cases if not cases[c][way]["passes"]], "forms to read": FORMS[way], "out because of": out[way]} for way in FORMS},
        "chosen": best,
        "chosen if U14 counted": min(left, key=lambda way: (-len(passed(way, ())), FORMS[way])),
    }
    (DATA / "choice.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
