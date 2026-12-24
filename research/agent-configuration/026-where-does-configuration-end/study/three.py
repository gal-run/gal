"""The proved program in Lean beside form.py, on the 3,000 cases of study 024. GAL's reader in Rust reads the same file in its own test, so three programs answer each case.

    python3 three.py            compares, and checks that the 2,000 cases for the product are what Lean says
    python3 three.py --write    writes those 2,000 cases. Half have actions of several parts, and half have rules about the text of an action. form.py knows neither, so the answers
                                are Lean's
"""
import concurrent.futures
import json
import pathlib
import random
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parents[3] / "products/gal/cli/tests/data"
sys.path.insert(0, str(HERE.parents[1] / "024-one-form-for-every-file/form"))


def lean(cases, at_once=2_500):
    """What the program in Follow.lean says about each case. No case depends on another one, so they are answered in parts, side by side."""
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        return [answer for part in pool.map(part_of, [cases[n:n + at_once] for n in range(0, len(cases), at_once)]) for answer in part]


def part_of(cases):
    """Its checks of the proofs come before the answer."""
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


def with_text(many):
    import cases
    cases.R = r = random.Random(20261225)
    some = []
    while len(some) < many:
        case = {k: v for k, v in cases.one().items() if k in ("items", "history", "event")}
        for item in case["items"]:
            for pattern in (item.get("on"), item.get("when", {}).get("after")):
                if pattern is not None and r.random() < (.6 if pattern is item.get("on") else .1):
                    pattern["text"] = r.choice(["fail", "^ok$", "o|x", "^failed"])
        if r.random() < .85:
            case["event"]["text"] = r.choice(["ok", "failed: 2", "", "line\nfailed", "box"])
        if any("text" in i.get("on", {}) for i in case["items"]):
            some.append(case)
    return some


def keep(many, plain, file, what):
    """Half of the cases that are kept are ones where it matters. In most made-up cases it doesn't, so many are made."""
    both = list(zip(many, lean(many), lean(plain), strict=True))
    chosen = [x for x in both if x[1] != x[2]][:500]
    assert len(chosen) == 500, len(chosen)
    chosen += [x for x in both if x[1] == x[2]][:500]
    text = json.dumps({"made by": "research/agent-configuration/026-where-does-configuration-end/study/three.py", "cases": [{**c, **a} for c, a, _ in chosen]}, separators=(",", ":")) + "\n"
    if "--write" in sys.argv:
        (DATA / file).write_text(text)
    assert (DATA / file).read_text() == text, f"{file} isn't what Lean says now"
    print(f"{len(chosen)} cases with {what}, which changes 500 of them")


def main():
    given = json.loads((DATA / "form-cases.json").read_text())["cases"]
    said = lean(given)
    wrong = [(n, k, a[k], b[k]) for n, (a, b) in enumerate(zip(given, said, strict=True)) for k in ("applies", "decide", "go on") if a[k] != b[k]]
    for n, k, study, proved in wrong[:5]:
        print(f"case {n}, {k}: form.py says {study}, Lean says {proved}\n  {json.dumps(given[n])}")
    assert not wrong, f"{len(wrong)} answers differ"
    print(f"{len(given)} cases: form.py and the proved program agree")

    many = with_parts(20_000)
    keep(many, [{**c, "history": [{k: v for k, v in e.items() if k != "part"} for e in c["history"]]} for c in many], "form-parts.json", "actions of several parts")
    many = with_text(20_000)
    keep(many, [{**c, "event": {k: v for k, v in c["event"].items() if k != "text"}} for c in many], "form-text.json", "rules about the text of an action")


main()
