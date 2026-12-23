#!/usr/bin/env python3
"""Gives the same file of written decisions to two models. The rules are in PROTOCOL.md.

    python3 study/ask.py FOUND.json REAL.json LINES.json OUT.json     FOUND is from study 022, REAL from 023, LINES from 028. All name projects: keep them private. Needs Claude Code, signed in.
    python3 study/ask.py --last FOUND.json OUT.json LAST.json         test 4, with the files in OUT"""
import concurrent.futures as cf, importlib.util, json, pathlib, random, re, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("line", HERE.parent.parent / "028-a-better-model-more-agents-or-one-line/study/ask.py"); line = importlib.util.module_from_spec(spec); spec.loader.exec_module(line)
line.MODELS["old"] = ("claude", "claude-opus-4-5")
ROUNDS = {"haiku": 2, "old": 1, "opus": 1}  # new rounds without a file
FILES = {"H": ("haiku", ("haiku", "opus")), "O": ("opus", ("haiku", "opus")), "V": ("old", ("old", "opus"))}  # who it is written for, and who gets it


def used():
    """The share of the weekly limit that is used."""
    p = subprocess.run(["claude", "-p", "Say ok", "--model", "claude-haiku-5-5", "--tools", "", "--output-format", "stream-json", "--verbose"], cwd=tempfile.mkdtemp(), stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
    return max((float(u) for u in re.findall(r'"seven_day":\{"utilization":([\d.]+)', p.stdout)), default=1.0)


def ask(job):
    name, kind, n, batch, known = job; text = line.bits.words(kind, batch, "files", random.Random(f"022 {kind} {n}")); lines = [f"P{i:02d}: {f['choice']}" for i, f in enumerate(batch) if (kind, f["project"]) in known]
    said = line.answers(name, text + ("\n\nThis is known:\n" + "\n".join(lines) if lines else ""), len(batch)); return {(kind, f["project"]): said.get(f"P{i:02d}") for i, f in enumerate(batch)}


def whole(found, asked):
    """Asks each (model, known decisions) about all decisions, several batches at a time."""
    if used() >= 0.95: sys.exit("the weekly limit is at 95%")
    jobs = [(model, *batch, known) for model, known in asked for batch in line.batches(found)]; n = len(jobs) // len(asked)
    with cf.ThreadPoolExecutor(8) as ex: got = list(ex.map(ask, jobs))
    return [{k: v for part in got[i:i + n] for k, v in part.items()} for i in range(0, len(got), n)]


def earlier(real, model):
    return {(r["kind"], p): r["answers"].get(f"P{i:02d}") for r in real if r["model"] == model and r["level"] == "files" for i, p in enumerate(r["projects"])}


def main(found, real, lines, out):
    found, real, lines = (json.loads(pathlib.Path(p).read_text()) for p in (found, real, lines)); truth = {(f["kind"], f["project"]): f["choice"] for f in found}
    rounds = {"haiku": [{(r["kind"], r["project"]): r["alone"] for r in lines["lines"]}], "old": [earlier(real, "opus 4.5")], "opus": [earlier(real, "opus 5.6")]}; new = [m for m, n in ROUNDS.items() for _ in range(n)]
    for model, answers in zip(new, whole(found, [(m, set()) for m in new])): rounds[model].append(answers)
    files = {f: {d for d in truth if any(r.get(d) != truth[d] for r in rounds[model])} for f, (model, _) in FILES.items()}; rows = lambda d: [[*k, v] for k, v in sorted(d.items())]
    done = {"choice": rows(truth), "rounds": {m: [rows(r) for r in rs] for m, rs in rounds.items()}, "files": {f: sorted(map(list, ds)) for f, ds in files.items()}}; save = lambda: pathlib.Path(out).write_text(json.dumps(done, indent=0) + "\n"); save()
    pairs = [(f, m) for f, (_, who) in FILES.items() for m in who]; done["with"] = {f"{f} {m}": rows(a) for (f, m), a in zip(pairs, whole(found, [(m, files[f]) for f, m in pairs]))}; save(); print("used", used())


def last(found, out, new):
    found, files = json.loads(pathlib.Path(found).read_text()), json.loads(pathlib.Path(out).read_text())["files"]; cases = [(f, m) for f in "HV" for m in ("haiku", "old") for _ in range(2)]; got = {}
    for (f, m), a in zip(cases, whole(found, [(m, {tuple(d) for d in files[f]}) for f, m in cases])): got.setdefault(f"{f} {m}", []).append([[*k, v] for k, v in sorted(a.items())])
    pathlib.Path(new).write_text(json.dumps(got, indent=0) + "\n"); print("used", used())


if __name__ == "__main__": last(*sys.argv[2:]) if sys.argv[1] == "--last" else main(*sys.argv[1:])
