"""Part 10: thinks only when it is surprised. The same requests as in part 9, on faults that weren't used before. The rules are in AMENDMENT-10.md.
    less.py L|A|B MODEL OUT.jsonl BUILD [MANY] [FIRST]      L is this program, A is Claude Code as it comes, B is Claude Code told to think little. Needs what deep.py needs."""
import difflib, json, math, os, random, re, shutil, subprocess, sys, time, tomllib
from collections import Counter
import deep, once, run

WORDS = """You decide for a coding agent, and a program carries out what you write. Answer with nothing but a list in this form:

[[query]]
effect = "write"
target = "path/of/a-file"
replace = ['''text that stands there exactly once''', '''the new text''']

[[query]]
effect = "say"
result = "What was done, in one sentence, for the person who asked."

The program has already looked for the parts of the project that the request is about. They are in the question, the likeliest first. Change as little as possible, and repeat only the lines that change. The tests run by themselves after a change.
If you aren't sure, don't think about it for long. Give up to four different changes, the likeliest first, and put `try = 1`, `try = 2` and so on into each "write". The program tries one after the other, each on the project as it is now, and keeps the first after which the tests pass.
If what you need isn't there, ask for all of it at once, and leave "say" out:

[[query]]
effect = "read"
target = "path/of/a-file: name_of_a_part"

[[query]]
effect = "find"
target = "a text that stands somewhere in the project"
"""
# A conversation: effort, letters of likely parts in full, likely parts that are only named, and its most questions. The second one starts anew, with more, when the first has failed
TALKS = [("low", 14_000, 40, 5), ("medium", 28_000, 200, 5), ("high", 40_000, 200, 8)]
MORE, WANTED = 6_000, 30_000   # letters of further likely parts after a surprise, and of the parts that the model asked for
COMMON = set("a an the of is it its to in and or not that this what who which one for on by with as at be are if no self str let mut fn pub some none vec string true false return match ref use impl mod def class function const var new".split())


def stems(text): return [re.sub(r"(ing|ed|es|s)$", "", w) for w in (x.lower() for x in re.findall(r"[A-Za-z][a-z]+|[A-Z]+(?![a-z])", text)) if w not in COMMON and len(w) > 1]


def near(words, docs, k=1.2, b=.75):
    """How well each text fits some words, by the measure that search engines have used since 1994 (BM25)."""
    n, among = len(docs), Counter(w for d in docs for w in d); mean = sum(sum(d.values()) for d in docs) / n
    return [sum(q * math.log(1 + (n - among[w] + .5) / (among[w] + .5)) * d[w] * (k + 1) / (d[w] + k * (1 - b + b * sum(d.values()) / mean)) for w, q in words.items() if w in d) for d in docs]


def places(root, wrong, most):
    """The lines of each failing test up to the point at which it failed, and not more than some."""
    out = []
    for name, said in wrong[:3]:
        at = re.search(r"panicked at (\S+?):(\d+):\d+", said); file = next((p for p in sorted((root / "products/gal/cli").rglob(at[1].split("/")[-1])) if str(p).endswith(at[1])), None) if at else None
        if file: lines = file.read_text().split("\n"); n = int(at[2]); first = max((i for i in range(n) if re.match(r"\s*fn \w+\(\) \{", lines[i])), default=0); out.append((str(file.relative_to(root)), n, "\n".join(lines[max(first, n - most):n + 2])))
    return out


def ranked(code, text, wrong, around):
    """The parts of the program, the likeliest first: by the words of the request, of the message, and of the lines that failed."""
    docs = [Counter(stems(n) * 4 + stems(deep.about(t)) * 3 + stems(t)) for _, n, t in code]; most = lambda t, m: Counter({w: min(c, m) for w, c in Counter(stems(t)).items()})
    a, b, c = near(most(text, 9), docs), near(most("\n".join(s[:900] for _, s in wrong), 2), docs), near(most("\n".join(t for _, _, t in around), 3), docs)
    score = [3 * x + y + z / 2 for x, y, z in zip(a, b, c)]; return [code[i] for i in sorted(range(len(code)), key=lambda i: -score[i])]


class Talk:
    """One open conversation. Only what is new is sent, and what was read before costs a tenth."""
    def __init__(self, root, model, env, effort):
        c = ["claude", "-p", "--model", model, "--effort", effort, "--system-prompt", WORDS, "--tools", "", "--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
        self.p = subprocess.Popen(c, cwd=root, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); self.was = Counter()

    def ask(self, words):
        """The answer, and what this question alone read, wrote and cost. Claude Code counts from the beginning of the conversation."""
        self.p.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": words}]}}) + "\n"); self.p.stdin.flush()
        d = next((e for e in map(json.loads, self.p.stdout) if e.get("type") == "result"), {"is_error": True, "result": "no answer"})
        if d.get("is_error"): raise SystemExit(f"stopped: {d.get('result')}")
        u = list(d["modelUsage"].values()); now = {"fresh": sum(m["inputTokens"] for m in u), "stored": sum(m["cacheCreationInputTokens"] for m in u), "from the cache": sum(m["cacheReadInputTokens"] for m in u), "wrote": sum(m["outputTokens"] for m in u), "dollars": d["total_cost_usd"]}
        used = {k: v - self.was[k] for k, v in now.items()} | {"questions": d["num_turns"]}; self.was = Counter(now); return d["result"], used

    def end(self): self.p.stdin.close(); self.p.wait(30)


def looked(every, step, wanted):
    """What a `read` or a `find` gives. A part that was read goes into the next question whole."""
    target = str(step.get("target", ""))
    if step.get("effect") == "find":
        rows = [(f, n, line.strip()[:160]) for f, n, t in every for line in t.split("\n") if target and target in line]; hits = [w for w in dict.fromkeys((f, n) for f, n, _ in rows) if "/src/" in w[0]][:3]
        wanted[:] = wanted + [w for w in hits if w not in wanted]; return f"find {target}:\n" + ("\n".join(f"{f}: {n}: {l}" for f, n, l in rows[:20]) or "nothing")   # whoever looks for a text wants to see where it stands
    file, _, name = target.partition(": "); name = name.strip(); hits = [(f, n) for f, n, _ in every if f.endswith(file.strip()) and name == n] or [(f, n) for f, n, t in every if name and f.endswith(file.strip()) and name in n + t.split("\n")[0]]
    wanted[:] = hits[:6] + [w for w in wanted if w not in hits[:6]]; like = [f"{f}: {n}" for f, n, _ in every if name and name.lower() in n.lower()][:5]
    return f"read {target}: " + ("it is below" if hits else "there is no such part" + (", but " + ", ".join(like) if like else ""))


def signs(fails): return [(n, s.split("note: run with")[0].partition("panicked at")[2].strip()) for n, s in fails]   # how a test fails, without what differs from run to run


def state(root): return {p: p.read_text() for p in sorted((root / "products/gal/cli").rglob("*.rs"))}


def restore(root, old):
    for path in state(root).keys() - old.keys(): path.unlink()
    for path, body in old.items():
        if path.read_text() != body: path.write_text(body)


def request(root, text, model, env):
    """One request. The program looks, the model decides, the program does it and checks. A change stays only if fewer tests fail after it."""
    total, said, came_of, wanted = {"questions": 0, "tries": 0}, None, [], []; well, out = deep.tests(root, env); wrong = deep.failed(out)
    for effort, room, names, most in TALKS:
        talk, shown, surprised, moved = Talk(root, model, env, effort), set(), False, False
        try:
            for turn in range(most):
                every = deep.collected(root); code = [p for p in every if "/src/" in p[0] and "#[test]" not in p[2] and len(p[2]) > 30]; around = places(root, wrong, 120 if effort != "low" else 16)
                order = ranked(code, text, wrong, around); whole, much, free = [], WANTED, room if not turn else MORE if surprised else 0
                for p in (p for w in wanted for p in every if p[:2] == w):
                    if len(p[2]) <= much and p not in whole and p not in shown: whole.append(p); much -= len(p[2])
                for p in order[:30]:
                    if len(p[2]) <= free and p not in whole and p not in shown and not p[2].startswith(("//!", "use ")): whole.append(p); free -= len(p[2])
                shown.update(whole); parts = [f"{f}: {n}\n```\n{t}\n```" for f, n, t in whole]
                failing = "The tests, run just now, " + ("all pass." if well else "fail:\n" + ("\n\n".join(f"{n}:\n{s.strip()[:900]}" for n, s in wrong[:3]) if wrong else out[-1500:])); lines = [f"{f}, up to line {n + 2}, where it failed:\n```\n{t}\n```" for f, n, t in around]
                if turn: ask = "\n\n".join([came_of[-1], *(["The tests that fail now:", failing, *lines] if moved else []), *(["Further parts of the project, whole:", *parts] if parts else [])])
                else:
                    by = {}
                    for f, n, t in [p for p in order if p not in whole][:names]: by.setdefault(f, []).append(f"{n} ({deep.about(t)})" if deep.about(t) else n)
                    ask = "\n\n".join(["Parts of the project, whole, the likeliest first:", *parts, "Parts that aren't shown:\n" + "\n".join(f"{f}: " + "; ".join(dict.fromkeys(ns)) for f, ns in by.items()), failing, *lines, *(["What somebody tried before you:", *came_of] if came_of else []), f"The request:\n{text}"])
                answer, used = talk.ask(ask)
                if "LOG" in os.environ: open(os.environ["LOG"], "a").write(f"\n######## {text}\n######## question {total['questions'] + 1}, {effort}, read {used['fresh'] + used['stored']} + {used['from the cache']}, wrote {used['wrote']}, ${used['dollars']:.5f}\n{ask}\n######## answer\n{answer}\n")
                for k, v in used.items(): total[k] = total.get(k, 0) + v
                total["largest"] = max(total.get("largest", 0), used["fresh"] + used["stored"] + used["from the cache"]); moved = False
                try: steps = once.listed(answer[max(answer.find("[[query]]"), 0):])   # a sentence before the list does no harm
                except (tomllib.TOMLDecodeError, KeyError) as why: surprised = True; came_of.append(f"This answer wasn't in the form: {why}. Nothing of it was done."); total["not in the form"] = total.get("not in the form", 0) + 1; continue
                came, before, kept, ran = [], state(root), None, False; said = next((s.get("result") for s in steps if s.get("effect") == "say"), None)
                for step in steps:
                    if step.get("effect") in ("read", "find"): came.append(looked(every, step, wanted))
                    elif step.get("effect") not in ("write", "say"): came.append(f"{step.get('effect')}: only read, find, write and say are possible")
                writes = [s for s in steps if s.get("effect") == "write"]
                for number in dict.fromkeys(s.get("try", 1) for s in writes):
                    restore(root, before); ok = True; total["tries"] += 1
                    for step in (s for s in writes if s.get("try", 1) == number):
                        ok, gave = once.did(root, step); came.append(f"write {step.get('target')}: {'done' if ok else 'FAILED: ' + gave}" + (f"\n- {step['replace'][0][:400]}\n+ {step['replace'][1][:400]}" if "replace" in step else ""))
                        if not ok: break
                    if not ok: continue
                    well, now = deep.tests(root, env); fails = deep.failed(now)
                    if well: return total | {"said": said, "ended": 0}
                    if not fails: came.append("After this the program can't be built:\n" + now[-700:]); continue
                    came.append("After this the same tests fail in the same way." if signs(fails) == signs(wrong) else f"After this {len(fails)} fail:\n" + "\n".join(f"{n}: {m[:400]}" for n, m in signs(fails)[:3]))
                    if len(fails) < len(wrong): kept = kept or (state(root), fails, now)
                    elif signs(fails) != signs(wrong):
                        was, new = ({f: n for f, n, _ in places(root, w, 16)} for w in (wrong, fails)); further = bool(new) and new.keys() <= was.keys() and all(n > was[f] for f, n in new.items())
                        came.append(("The test gets further with it, so this is a part of the repair, and a case is still missing. " if further else "So the failure only moved. ") + "It stops here now:\n" + "\n".join(f"{f}, up to line {n + 2}:\n```\n{t}\n```" for f, n, t in places(root, fails, 16)[:1 if ran else 2])); ran = True
                if kept: after, wrong, out = kept; restore(root, after); moved = True; came.append("The first of them after which fewer tests fail was kept.")
                elif writes: restore(root, before); came.append("Every change was taken back. The project is as it was, so a new change has to hold all of the repair, also what was right in these.")
                surprised = bool(writes) or any("there is no such part" in c or c.endswith(":\nnothing") for c in came)
                came_of.append("What came of this answer:\n" + "\n".join(came))
        finally: talk.end()
    return total | {"said": said, "ended": 1}


def shipped(effort):
    """Claude Code as it comes, or with its own switch for thinking less."""
    def way(root, text, model, env):
        c = ["claude", "-p", text, "--model", model, *(["--effort", effort] if effort else []), "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--output-format", "stream-json", "--verbose", "--allowedTools", *run.ALLOWED, *deep.ALSO]
        p = subprocess.run(c, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1800); return run.counted(p.stdout, p.stderr) | {"ended": 0}
    return way


def main(way, model, out, build, many="1", first="0"):
    faults = deep.faults(); some = random.Random(9).sample(faults, len(faults))[int(first):int(first) + int(many)]   # the same order as in part 9
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")} | {"CARGO_TARGET_DIR": build, "CARGO_BUILD_JOBS": "3"}
    if way in "LB": env["FORCE_PROMPT_CACHING_5M"] = "1"   # what was read is stored for five minutes and not for an hour, which costs less
    for number, fault in enumerate(some, int(first)):
        top, root = deep.project(fault); before = deep.source(root); assert not deep.tests(root, env)[0], fault[0]
        text = f"Something is wrong in this program: {fault[0]}. Find out where, and repair it. Don't change the tests."; start = time.time()
        each = {"L": request, "A": shipped(None), "B": shipped("low")}[way](root, text, model, env); seconds = round(time.time() - start)
        changed = {n: "".join(difflib.unified_diff(before.get(n, "").splitlines(True), t.splitlines(True), n=1)) for n, t in deep.source(root).items() if before.get(n) != t}
        failing = deep.judged(root, env); row = {"way": way, "model": model, "number": number, "fault": fault[0], "right": failing == [], "failing": failing, "changed": changed, "seconds": seconds, "read": each["fresh"] + each["stored"] + each["from the cache"], **each, "room": getattr(run, "room", None)}
        with open(out, "a") as f: f.write(json.dumps(row) + "\n")
        print(json.dumps({k: row[k] for k in ("way", "number", "fault", "right", "questions", "read", "wrote", "dollars", "seconds")}), flush=True); shutil.rmtree(top)


if __name__ == "__main__": main(*sys.argv[1:])
