#!/usr/bin/env python3
"""Asks older versions of a model what studies 021 and 022 asked. The rules are in PROTOCOL.md.

    python3 study/age.py FOUND.json ANSWERS-022.json PRIVATE.json data/made-up.json     FOUND, ANSWERS and PRIVATE name projects: keep them private. Needs Claude Code, signed in."""
import concurrent.futures as cf, importlib.util, json, pathlib, random, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
def load(name, path): spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
bits, forces = load("bits", HERE.parent.parent / "022-how-many-bits-does-an-instruction-hold/study/ask.py"), load("forces", HERE.parent.parent / "021-which-forces-act/study/ask.py")
OLDER = {f"opus {v}": ("claude", "claude-opus-" + v.replace(".", "-")) for v in ("4.5", "4.8", "5", "5.5")}
for m in (bits.worth, forces.worth): m.MODELS.update(OLDER)


def made_up(job):
    name, turn = job; worth = forces.worth; rng = random.Random(f"023 {name} {turn}"); questions = worth.draw(rng); folder = pathlib.Path(tempfile.mkdtemp(prefix="gal-age-"))
    (folder / ".git/objects").mkdir(parents=True); (folder / ".git/refs").mkdir(); (folder / ".git/HEAD").write_text("ref: refs/heads/main\n")
    for n, t in worth.files("claude", "2", questions, rng).items(): (folder / n).write_text(t)
    told, info = forces.request(name, folder, worth.task(questions, rng), "told"); return {"model": name, "turn": turn, "questions": questions, "told": told, "request": info}


def main(found, answers, private, public):
    found = json.loads(pathlib.Path(found).read_text()); jobs = []
    for kind in bits.find.KINDS:  # the same order and the same batches as in study 022
        mine = [f for f in found if f["kind"] == kind]; random.Random(f"022 {kind}").shuffle(mine)
        jobs += [(m, kind, "files", i // bits.BATCH, mine[i:i + bits.BATCH]) for i in range(0, len(mine), bits.BATCH) for m in OLDER]
    with cf.ThreadPoolExecutor(6) as ex:
        a = [ex.submit(made_up, (m, t)) for t in range(3) for m in OLDER]; real = list(ex.map(bits.one, jobs)); pathlib.Path(public).write_text(json.dumps([x.result() for x in a], indent=0) + "\n")
    pathlib.Path(private).write_text(json.dumps(real + [{**r, "model": "opus 5.6"} for r in json.loads(pathlib.Path(answers).read_text()) if r["model"] == "opus" and r["level"] == "files"], indent=0) + "\n")


if __name__ == "__main__": main(*sys.argv[1:])
