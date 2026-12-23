"""A second model sorts every name of data/names.json, without knowing our answer: python3 study/second.py

It writes data/second.json. Needs Codex, signed in. With `--count` it asks nobody and writes data/agreement.json.
"""
import collections
import concurrent.futures
import json
import pathlib
import random
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent.parent
MODEL = "gpt-6.3-astra"
KINDS = ["rule", "given", "event", "worked out", "label", "none"]
RULES = """Each line below is the name of one field that software gives to an AI agent, a run of it, a session or a step: a number, the name, and the systems whose published schemas have it.
Give each name the first kind that fits, from top to bottom:
rule        does somebody write it before the run, to decide what the model gets or what happens to its answer?
given       is it the model, or the world in which the agent works?
event       does it say what happened at one step, and can nothing else tell it?
worked out  can it be computed from the kinds above?
label       does it only name, number or show something? If all of these were exchanged for others, the same would happen
none        it changes what an agent does, and it fits none of the five above
Judge from the names. Don't open files and don't run commands. Answer with one JSON object and nothing else: every number as a key, and the kind as its value.

"""


def ask(batch):
    text = RULES + "\n".join(f"{n} | {name} | {', '.join(systems)}" for n, name, systems in batch)
    with tempfile.TemporaryDirectory(prefix="gal-second-") as folder:
        last = pathlib.Path(folder) / "last.txt"
        command = ["codex", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check", "-s", "read-only", "-C", folder, "-m", MODEL, "-o", str(last), "-"]
        subprocess.run(command, input=text, capture_output=True, text=True, timeout=900, check=True)
        said = last.read_text()
    answers = json.loads(said[said.index("{"):said.rindex("}") + 1])
    wanted = {str(n) for n, *_ in batch}
    if set(answers) != wanted or not set(answers.values()) <= set(KINDS):
        raise ValueError(f"not an answer for each name: {len(answers)} of {len(wanted)}, {set(answers.values()) - set(KINDS)}")
    return answers


def sort():
    names = json.loads((HERE / "data/names.json").read_text())["names"]
    all_names = [(n, name, systems) for n, (name, systems) in enumerate(names.items())]
    random.Random("030 second sorter").shuffle(all_names)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        answers = {k: v for part in pool.map(ask, [all_names[i:i + 128] for i in range(0, len(all_names), 128)]) for k, v in part.items()}
    write("second", {"model": MODEL, "names": {name: answers[str(n)] for n, name in enumerate(names)}})


def kappa(one, two):
    n = len(one)
    same = sum(a == b for a, b in zip(one, two, strict=True)) / n
    first, second = collections.Counter(one), collections.Counter(two)
    chance = sum(first[k] * second[k] for k in first) / n ** 2
    return {"same": round(same, 4), "kappa": round((same - chance) / (1 - chance), 3)}


def count():
    ours = {name: v["kind"] for name, v in json.loads((HERE / "data/fields.json").read_text())["names"].items()}
    theirs = json.loads((HERE / "data/second.json").read_text())["names"]
    one, two = [ours[n] for n in ours], [theirs[n] for n in ours]
    needs = {"rule", "event"}
    write("agreement", {
        "names": len(one), "five kinds": kappa(one, two), "needs a word or not": kappa([k in needs for k in one], [k in needs for k in two]),
        "second sorter": dict(collections.Counter(two).most_common()), "none of the five": [n for n in ours if theirs[n] == "none"],
        "differ": {f"{a} here, {b} there": c for (a, b), c in collections.Counter(p for p in zip(one, two, strict=True) if p[0] != p[1]).most_common()},
    })


def write(name, what):
    (HERE / f"data/{name}.json").write_text(json.dumps(what, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    if sys.argv[1:] != ["--count"]:
        sort()
    count()
