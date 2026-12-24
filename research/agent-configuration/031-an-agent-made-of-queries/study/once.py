"""Part 8: an agent that asks once. The 40 requests of session.py, each as one question whose answer is a list in the form of GAL. The rules are in AMENDMENT-8.md.
    once.py MODEL OUT.json [MANY]      Needs Claude Code, signed in, and node."""
import fnmatch, json, os, pathlib, random, re, shlex, subprocess, sys, tempfile, time, tomllib
import long, run, session

WORDS = """You decide for a coding agent, and a program carries out what you write. Answer with nothing but a list in this form, in the order in which it is to be done:

[[query]]
effect = "write"
target = "path/of/a-file"
replace = ['''text that stands there exactly once''', '''the new text''']

[[query]]
effect = "write"
target = "path/of/a-new-file"
result = '''
the whole text of the file
'''

[[query]]
effect = "run"
target = "a command"

[[query]]
effect = "say"
result = "What was done, in one sentence, for the person who asked."

Each command has to end well. If one doesn't, you are asked again with what it printed. Run the tests that show that the work is right.
If you must see something first, ask for it with effect = "read" and a path, or with effect = "run", and leave "say" out. Then you are asked again with what it gave."""
MOST = 8          # questions for one request
LETTERS = 24_000  # of files in one question
NAME = re.compile(r"[\w./-]+\.\w+")


def files(root):
    return sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and ".git" not in p.parts)


def about(root, text):
    """The files that the request names, and those that belong to them by name: a module and its tests."""
    every = files(root); named = [n for n in NAME.findall(text) if n in every]
    stems = {re.split(r"[.-]", pathlib.Path(n).name)[0] for n in NAME.findall(text) if "/" in n}
    return list(dict.fromkeys(named + [f for f in every if re.split(r"[.-]", pathlib.Path(f).name)[0] in stems]))


def question(root, text, before):
    parts, room = [], LETTERS
    for name in about(root, text):
        body = (root / name).read_text(errors="replace")
        if len(body) <= room: parts.append(f"{name}:\n```\n{body.rstrip()}\n```"); room -= len(body)
    parts.append(f"The project has {len(files(root))} files in all.")
    parts.append(f"The request:\n{text}")
    return "\n\n".join(parts + before)


def asked(root, words, model, env, told=WORDS):
    """One question to the model, through Claude Code's own settings: without tools, so that nothing else goes along."""
    c = ["claude", "-p", "--model", model, "--system-prompt", told, "--tools", "", "--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--output-format", "json"]
    p = subprocess.run(c, cwd=root, env=env, input=words, capture_output=True, text=True, timeout=300); d = json.loads(p.stdout)
    if d.get("is_error"): raise SystemExit(f"stopped: {d.get('result')}")
    u = list(d["modelUsage"].values())
    return d["result"], {"questions": d["num_turns"], "fresh": sum(m["inputTokens"] for m in u), "stored": sum(m["cacheCreationInputTokens"] for m in u), "from the cache": sum(m["cacheReadInputTokens"] for m in u), "wrote": sum(m["outputTokens"] for m in u), "dollars": d["total_cost_usd"]}


def inside(root, name):
    """A file of the project, also behind a link."""
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or ".git" in path.relative_to(root.resolve()).parts: raise ValueError(f"{name} is outside the project")
    return path


def allowed(command):
    """The commands that the other ways allow. Nothing goes through a shell, so one command stays one."""
    return any(fnmatch.fnmatch(command, a[5:-1]) for a in run.ALLOWED if a.startswith("Bash("))


def did(root, step):
    """Carries out one step. Gives (went well, what came back)."""
    effect, target = step.get("effect"), step.get("target", "")
    try:
        if effect == "read": return True, inside(root, target).read_text(errors="replace")[:LETTERS]
        if effect == "write":
            path = inside(root, target)
            if "replace" in step:
                old, new = step["replace"]; body = path.read_text(); n = body.count(old)
                if n != 1 or not old: return False, f"the text to replace stands there {n} times"
                path.write_text(body.replace(old, new))
            else: path.parent.mkdir(parents=True, exist_ok=True); path.write_text(step["result"])
            return True, ""
        if effect == "run":
            if not allowed(target): return False, "this command isn't allowed"
            p = subprocess.run(shlex.split(target), cwd=root, capture_output=True, text=True, timeout=60); return p.returncode == 0, (p.stdout + p.stderr)[-3000:]
        return False, f"there is no effect {effect!r}"
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as why: return False, f"{type(why).__name__}: {why}"


def listed(answer):
    """The list in an answer, also when it stands in a fence."""
    text = re.sub(r"^```\w*\n|\n```\s*$", "", answer.strip())
    return tomllib.loads(text)["query"]


def request(root, text, model, env):
    """One request, from the question to the end."""
    total, before, said = {}, [], None
    for _ in range(MOST):
        answer, used = asked(root, question(root, text, before), model, env)
        for k, v in used.items(): total[k] = total.get(k, 0) + v
        total["largest"] = max(total.get("largest", 0), used["fresh"] + used["stored"] + used["from the cache"])
        try: steps = listed(answer)
        except (tomllib.TOMLDecodeError, KeyError) as why: before = [f"Your last answer wasn't in the form: {why}. Nothing of it was done."]; total["not in the form"] = total.get("not in the form", 0) + 1; continue
        came = []; said = next((s.get("result") for s in steps if s.get("effect") == "say"), None); well = True
        for step in (s for s in steps if s.get("effect") != "say"):
            well, gave = did(root, step); came.append(f"{step.get('effect')} {step.get('target')}: {'done' if well else 'FAILED'}" + (f"\n{gave}" if gave and (not well or said is None) else ""))
            if not well: break
        if well and said is not None: return total | {"said": said, "ended": 0}
        before = ["You were asked before. The files above are as they are now, after this:\n" + "\n".join(came) + ("" if well else "\nWhat stood after it in your list wasn't done.")]
    return total | {"said": said, "ended": 1}


def main(model, out, many="40"):
    nouns = long.NOUNS; top = pathlib.Path(tempfile.mkdtemp(prefix="gal-once-")); root = top / "shop"
    for d in ("src", "test"): (root / d).mkdir(parents=True)
    rnd = random.Random(31); wrong = {n: rnd.randrange(len(long.FAULTS)) for n in nouns}
    for i, n in enumerate(nouns): (root / f"src/{n}.js").write_text(long.source(i, n, wrong[n])); (root / f"test/{n}.test.js").write_text(long.test(n))
    (root / "package.json").write_text('{ "name": "shop", "type": "module" }\n'); subprocess.run(["git", "init", "-q", root])
    rows = session.requests(int(many), nouns, wrong); env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}; start = time.time()
    each = [request(root, text, model, env) for text, _, _ in rows]; seconds = round(time.time() - start); right = 0
    for i, (_, n, check) in enumerate(rows):
        (root / f"test/judge-{i}.test.js").write_text(check); right += subprocess.run(["node", "--test", f"test/judge-{i}.test.js"], cwd=root, capture_output=True).returncode == 0
    total = {k: sum(e.get(k, 0) for e in each) for k in ("questions", "fresh", "stored", "from the cache", "wrote", "ended", "not in the form")}
    row = {"way": "O", "model": model, "many": len(rows), "right": right, **total, "read": total["fresh"] + total["stored"] + total["from the cache"], "dollars": round(sum(e["dollars"] for e in each), 5), "largest": max(e["largest"] for e in each),
           "seconds": seconds, "read by each": [e["fresh"] + e["stored"] + e["from the cache"] for e in each], "questions of each": [e["questions"] for e in each]}
    pathlib.Path(out).write_text(json.dumps(row) + "\n"); print(json.dumps(row), root, flush=True); print(each[0]["said"])


if __name__ == "__main__": main(*sys.argv[1:])
