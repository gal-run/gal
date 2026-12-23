"""The proved program in Lean beside form.py, on the 3,000 cases of study 024. GAL's reader in Rust reads the same file in its own test, so three programs answer each case.

    python3 three.py            compares, and checks that the 1,000 cases for the product are what Lean says
    python3 three.py --write    writes those 1,000 cases. They have actions of several parts, which form.py doesn't know, so the answers are Lean's
"""
import json
import pathlib
import random
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parents[3] / "products/gal/cli/tests/data"
sys.path.insert(0, str(HERE.parents[1] / "024-one-form-for-every-file/form"))


def lean(cases):
    """What the program in Follow.lean says about each case. Its checks of the proofs come before the answer."""
    with tempfile.TemporaryDirectory() as folder:
        file = pathlib.Path(folder, "cases.json")
        file.write_text(json.dumps({"cases": cases}))
        out = subprocess.run(["lean", "--run", str(HERE.parent / "formal/Follow.lean"), str(file)], capture_output=True, text=True)
        assert out.returncode == 0, out.stderr + out.stdout
        return json.loads(out.stdout.splitlines()[-1])


def with_parts(many):
    import cases
    cases.R = r = random.Random(20261224)
    some = []
    while len(some) < many:
        case = cases.one()
        if len(case["history"]) < 2 or not any("just" in i.get("when", {}) or "events" in i.get("when", {}) for i in case["items"]):
            continue
        for event in case["history"][:-1]:
            if event["by"] != "harness" and r.random() < .5:
                event["part"] = True
        some.append({k: case[k] for k in ("items", "history", "event")})
    return some


def main():
    given = json.loads((DATA / "form-cases.json").read_text())["cases"]
    said = lean(given)
    wrong = [(n, k, a[k], b[k]) for n, (a, b) in enumerate(zip(given, said, strict=True)) for k in ("applies", "decide", "go on") if a[k] != b[k]]
    for n, k, study, proved in wrong[:5]:
        print(f"case {n}, {k}: form.py says {study}, Lean says {proved}\n  {json.dumps(given[n])}")
    assert not wrong, f"{len(wrong)} answers differ"
    print(f"{len(given)} cases: form.py and the proved program agree")

    # Without their parts, some of the cases have to come out differently, or they would test nothing. In most made-up cases that isn't so, so more are made and
    # half of those that stay are ones where the parts matter.
    many = with_parts(20_000)
    alone = lean([{**c, "history": [{k: v for k, v in e.items() if k != "part"} for e in c["history"]]} for c in many])
    both = list(zip(many, lean(many), alone, strict=True))
    chosen = [x for x in both if x[1] != x[2]][:500]
    matter = len(chosen)
    assert matter == 500, matter
    chosen += [x for x in both if x[1] == x[2]][:500]
    parts, answers = [x[0] for x in chosen], [x[1] for x in chosen]
    text = json.dumps({"made by": "research/agent-configuration/026-where-does-configuration-end/study/three.py", "cases": [{**c, **a} for c, a in zip(parts, answers, strict=True)]}, separators=(",", ":")) + "\n"
    file = DATA / "form-parts.json"
    if "--write" in sys.argv:
        file.write_text(text)
    assert file.read_text() == text, f"{file} isn't what Lean says now"
    print(f"{len(parts)} cases with actions of several parts, of which the parts change {matter}")


main()
