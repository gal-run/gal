#!/usr/bin/env python3
"""Asks real agents for decisions that nobody can guess, and gives them the missing bits in different ways. The rules are in PROTOCOL.md.

    python3 study/ask.py data/answers.json     72 requests. Needs Claude Code and Codex, signed in."""
import concurrent.futures as cf, importlib.util, json, pathlib, random, re, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("worth", HERE.parent.parent / "020-what-is-a-configuration-worth/study/ask.py"); worth = importlib.util.module_from_spec(spec); spec.loader.exec_module(worth)
SEED, ROUNDS, MISSING = "021", 6, 2
RULES = "Don't open files and don't run commands. "


def request(name, folder, words, wants):
    """One request, repeated once if it ran a command or gave no readable answer."""
    client, model = worth.MODELS[name]
    for attempt in (1, 2):
        start = time.time(); text, ran, info = worth.ask(client, model, folder, words); m = re.search(r"\{.*\}", text, re.S)
        try: given = json.loads(m[0]) if m else {}
        except ValueError: given = {}
        if given and not ran: break
    print(name, wants, "attempt", attempt, "answers", len(given), "ran", ran, round(time.time() - start), "s", info, flush=True)
    return given, {"attempts": attempt, "commands": ran, "valid": bool(given) and not ran, "info": info}


def one(name, turn):
    rng = random.Random(f"{SEED} {name} {turn}"); questions = worth.draw(rng); client = worth.MODELS[name][0]
    folder = pathlib.Path(tempfile.mkdtemp(prefix="gal-forces-")); (folder / ".git/objects").mkdir(parents=True); (folder / ".git/refs").mkdir(); (folder / ".git/HEAD").write_text("ref: refs/heads/main\n")
    for n, t in worth.files(client, str(MISSING), questions, rng).items(): (folder / n).write_text(t)
    task = worth.task(questions, rng); right = {q["module"]: q["names"][q["right"]] for q in questions}
    told, a = request(name, folder, task, "told")
    verdict = "\n".join(f"{m}: {told.get(m)} is {'right' if told.get(m) == right[m] else 'wrong'}" for m in right)
    again, b = request(name, folder, task + "\n\nYou answered this before, and each answer was checked:\n" + verdict + "\n\nAnswer again for every module, with the same kind of JSON object. Keep the names that were right.", "refused")
    ask, c = request(name, folder, task.replace("Give one name for every module. ", "").split("Answer only with")[0] + "Before you answer, you may ask one yes-or-no question about each module, of this form: is the right name one of these? "
                     'Give the names for your question. Answer only with a JSON object like {"M00": ["name", "name"], "M01": ["name"]}.\n\n' + task.split("\n\n", 1)[1], "question")
    listed = {m: [str(x) for x in v] if isinstance(v, list) else [str(v)] for m, v in ask.items()}
    replies = "\n".join(f"{m}: is it one of {', '.join(listed[m])}? {'Yes' if right[m] in listed[m] else 'No'}." for m in right if m in listed)
    final, d = request(name, folder, task + "\n\nYou asked one question about each module before, and got these replies:\n" + replies, "asked")
    return {"model": name, "turn": turn, "questions": questions, "told": told, "refused": again, "asked for": listed, "asks": final, "requests": {"told": a, "refused": b, "question": c, "asks": d}}


def main(out):
    out = pathlib.Path(out); have = json.loads(out.read_text()) if out.exists() else []; have = [r for r in have if all(q["valid"] for q in r["requests"].values())]
    done = {(r["model"], r["turn"]) for r in have}; jobs = [(n, t) for t in range(ROUNDS) for n in worth.MODELS if (n, t) not in done]
    with cf.ThreadPoolExecutor(6) as ex: have += ex.map(lambda j: one(*j), jobs)
    out.write_text(json.dumps(sorted(have, key=lambda r: (r["model"], r["turn"])), indent=0) + "\n")


if __name__ == "__main__": main(*sys.argv[1:])
