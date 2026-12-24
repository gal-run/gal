"""Part 9: requests that name nothing. One fault at a time in a real program, the command line tool of GAL in Rust, told only by what goes wrong. The rules are in AMENDMENT-9.md.
    deep.py A|O MODEL OUT.jsonl BUILD [MANY] [FIRST]      Needs Claude Code, signed in, and cargo. BUILD is a folder for what cargo builds, one for each way."""
import difflib, importlib.util, json, os, pathlib, random, re, shlex, shutil, subprocess, sys, tempfile, time, tomllib
import once, run

TOP = pathlib.Path(__file__).resolve().parents[4]
CHECK = "cargo test --quiet --lib --test form --test apply"   # what the project's own list of faults uses
TOLD = f"The tests of this project: `{CHECK}`. The program is in products/gal/cli.\n"
ALSO = ["Bash(cargo test *)", "Bash(cargo check *)", "Bash(cargo build *)", "Bash(cd *)", "Bash(grep *)", "Bash(rg *)", "Bash(sed -n *)", "Bash(head *)", "Bash(tail *)", "Bash(wc *)", "Bash(find *)"]
WORDS = once.WORDS.split("If you must see")[0] + """If you must see something first, ask for all of it at once, and leave "say" out. Then you are asked again with what it gave:

[[query]]
effect = "read"
target = "path/of/a-file: name_of_a_function"

[[query]]
effect = "find"
target = "a text that stands somewhere in the project"

Don't ask for what is here already. When you know enough, write the change, and "say" with it. The project's tests run by themselves after a change, so don't run them."""
TRIALS, CALLED, SEEN, OUTLINE = 8_000, 16_000, 48_000, 48_000   # letters of the failing tests, of what they call, of all pieces, and of the list of all parts


def faults():
    f = TOP / "research/agent-configuration/026-where-does-configuration-end/study/broken.py"
    s = importlib.util.spec_from_file_location("broken", f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.FAULTS


def project(fault):
    """A copy of the program with one fault in it, and nothing that tells where it is."""
    top = pathlib.Path(tempfile.mkdtemp(prefix="gal-deep-")); root = top / "gal"
    for part in (TOP / "products/gal/cli", *(TOP / "research/agent-configuration").glob("0*/data")): shutil.copytree(part, root / part.relative_to(TOP), ignore=shutil.ignore_patterns("target"), copy_function=shutil.copy)
    _, file, right, wrong = fault; path = root / "products/gal/cli/src" / file; text = path.read_text(); assert text.count(right) == 1; path.write_text(text.replace(right, wrong))
    (root / "CLAUDE.md").write_text(TOLD); subprocess.run(["git", "init", "-q", root]); return top, root


def tests(root, env):
    p = subprocess.run(shlex.split(CHECK), cwd=root / "products/gal/cli", env=env, capture_output=True, text=True, timeout=600); return p.returncode == 0, p.stdout + p.stderr


TESTS = re.compile(r"^#\[cfg\(test\)\]\nmod tests \{.*\Z", re.M | re.S)   # the tests at the end of a file. A single `#[cfg(test)]` further up isn't the beginning of them


def source(root): return {f.name: f.read_text() for f in sorted((root / "products/gal/cli/src").glob("*.rs"))}


def judged(root, env):
    """The tests that fail when they are all as they were before the agent came. Nothing else is put back. None if the program can't be built."""
    cli = root / "products/gal/cli"; old = TOP / "products/gal/cli"; shutil.rmtree(cli / "tests"); shutil.copytree(old / "tests", cli / "tests")
    for f in (old / "src").glob("*.rs"):
        now, theirs = cli / "src" / f.name, TESTS.search(f.read_text())
        if theirs and now.exists(): now.write_text(TESTS.sub("", now.read_text()).rstrip("\n") + "\n\n" + theirs[0])
    for _ in range(2):   # a second time if it fails, so that a slow moment of the computer doesn't count against anyone
        well, out = tests(root, env); names = [n for n, _ in failed(out)]
        if well: return []
    return names or None


def control(build, part="0", parts="1", words=""):
    """The judge itself: without a repair every fault is wrong, and with the right line back every one is right."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")} | {"CARGO_TARGET_DIR": build, "CARGO_BUILD_JOBS": "4"}; some = random.Random(9).sample(faults(), len(faults()))
    for fault in (some[:12] + some[100:110])[int(part)::int(parts)]:
        if words not in fault[0]: continue
        top, root = project(fault); wrong = judged(root, env); shutil.copy(TOP / "products/gal/cli/src" / fault[1], root / "products/gal/cli/src" / fault[1]); right = judged(root, env); shutil.rmtree(top)
        print("ok" if wrong != [] and right == [] else "THE JUDGE IS WRONG", fault[0], wrong, right, flush=True)


# ---- what the program works out before it asks

def pieces(path, name):
    """A file in pieces that stand for themselves: (file, name of the piece, text). A long piece is taken apart once more, one step further in."""
    def parts(lines, depth):
        out, now = [], []
        for line in lines:
            starts = line.strip() and len(line) - len(line.lstrip()) == depth and not re.match(r"\s*[)\]}]", line)
            if starts and now and not now[-1].strip(): out.append(now); now = []
            now.append(line)
        return out + [now] if now else out
    found = []
    for part in parts(path.read_text(errors="replace").split("\n"), 0):
        small = [part] if sum(map(len, part)) < 3000 or len(parts(part, 4)) < 3 else parts(part, 4)
        for one in small:
            text = "\n".join(one).strip("\n")
            called = re.search(r"^\s*(?:pub(?:\([^)]*\))? )?(?:async )?(?:fn|struct|enum|const|static|type|impl|trait|mod|def|class|function)\s+([^\s({:;=]+(?: for \w+)?)", text, re.M)
            if text.strip(): found.append((name, called[1] if called else one[0].strip()[:50], text))
    return found


def failed(out):
    """Which tests fail, and what each of them says."""
    return re.findall(r"^---- (\S+) stdout ----\n(.*?)(?=^---- |^\nfailures:|\Z)", out, re.M | re.S)


def about(text):
    """What a piece is for: the first sentence of the comment above it."""
    lead = []
    for line in text.split("\n"):
        if not (word := re.match(r"\s*(?:///|//!|//|#(?!\[)|/?\*+|\"\"\")\s?(.*)", line)): break
        lead.append(word[1])
    return re.split(r"(?<=[.:]) ", " ".join(lead).strip())[0][:130]


def called(every, start, room):
    """The pieces that some pieces name, the nearest first: what they call, and what that calls."""
    named, found, wave = {}, [], list(start)
    for p in every: named.setdefault(p[1], []).append(p)
    while wave and room > 0:
        calls = dict.fromkeys((f, w) for f, _, t in wave for w in re.findall(r"\b([a-z_]\w+)(?:::<[^>]*>)?\(", t)); wave = []
        for f, w in calls:
            here = [p for p in named.get(w, ()) if p[0] == f] or named.get(w, ())   # of several with one name, the one in the same file
            if len(here) > 2: continue
            for p in here:
                if p not in found and p not in start and len(p[2]) <= room: found.append(p); wave.append(p); room -= len(p[2])
    return found


def collected(root):
    cli = root / "products/gal/cli"; return [p for f in sorted([*cli.glob("src/*.rs"), *cli.glob("tests/*.rs")]) for p in pieces(f, str(f.relative_to(root)))]


def request(root, text, model, env):
    """One request: the program looks, the model decides, the program does it and checks."""
    total, said, happened = {"questions": 0}, None, []; well, out = tests(root, env); wrong = failed(out); every = collected(root)
    names = {n.split("::")[-1] for n, _ in wrong}; keys, room = [], TRIALS   # the tests that fail go along whole
    for f, n, body in every:
        if n in names and len(body) <= room: keys.append((f, n)); room -= len(body)
    code = [p for p in every if "/src/" in p[0] and "#[test]" not in p[2]]
    keys = [(f, n) for f, n, _ in called(code, [p for p in every if p[:2] in keys], CALLED)] + keys
    for turn in range(once.MOST):
        every = collected(root); now, room = [], SEEN
        for f, n in reversed(keys):   # the newest first, as they are now
            for p in every:
                if p[:2] == (f, n) and p not in now and len(p[2]) <= room: now.insert(0, p); room -= len(p[2])
        outline = {}
        for f, n, t in every:
            if "/src/" in f and "#[test]" not in t: outline.setdefault(f, []).append(n if turn or not about(t) else f"{n} ({about(t)})")
        parts = [f"{f}: {n}\n```\n{t}\n```" for f, n, t in now]
        tell = "\n\n".join(f"{n}:\n{gave.strip()[:900]}" for n, gave in wrong[:4]) if wrong else out[-1500:]
        ask = "\n\n".join(["What the project has, by file:\n" + "\n".join(f"{f}:\n" + (", " if turn else "\n").join(dict.fromkeys(ns)) for f, ns in outline.items())[:OUTLINE], "Parts of it that you have seen, as they are now: " + ", ".join(n for _, n, _ in now), *parts,
                           ("The project's tests, run just now, all pass." if well else f"The project's tests, run just now, fail:\n{tell}"), TOLD + f"The request:\n{text}", *happened])
        answer, used = once.asked(root, ask, model, env, WORDS)
        if "LOG" in os.environ: open(os.environ["LOG"], "a").write(f"\n######## {text}\n######## question {turn + 1}, {used['stored']} tokens\n{ask[-3500:]}\n######## answer\n{answer}\n")
        for k, v in used.items(): total[k] = total.get(k, 0) + v
        total["largest"] = max(total.get("largest", 0), used["fresh"] + used["stored"] + used["from the cache"])
        try: steps = once.listed(answer)
        except (tomllib.TOMLDecodeError, KeyError) as why: happened = [f"Your last answer wasn't in the form: {why}. Nothing of it was done."]; total["not in the form"] = total.get("not in the form", 0) + 1; continue
        came, wrote, ok = [], False, True; said = next((s.get("result") for s in steps if s.get("effect") == "say"), None)
        for step in steps:
            effect, target = step.get("effect"), str(step.get("target", ""))
            if effect == "say": continue
            if effect == "read":
                file, _, name = target.partition(": "); hits = [(f, n) for f, n, _ in every if f.endswith(file.strip()) and (name.strip() == n or not name)]
                if name and not hits: hits = [(f, n) for f, n, t in every if f.endswith(file.strip()) and name.strip() in n + t.split("\n")[0]]
                keys = [k for k in keys if k not in hits[:12]] + hits[:12]; like = [f"{f}: {n}" for f, n, _ in every if name.strip() and name.strip().lower() in n.lower()][:5]; came.append(f"read {target}: " + ("it is above" if hits else "there is no such part" + (", but " + ", ".join(like) if like else "")))
            elif effect == "find":
                rows = [f"{f}: {n}: {line.strip()[:160]}" for f, n, t in every for line in t.split("\n") if target in line]; came.append(f"find {target}:\n" + ("\n".join(rows[:20]) or "nothing"))
            else:
                ok, gave = once.did(root, step); wrote |= effect == "write"; came.append(f"{effect} {target}: {'done' if ok else 'FAILED: ' + gave}")
                if effect == "write" and ok and "replace" in step: came[-1] += f"\n- {step['replace'][0][:300]}\n+ {step['replace'][1][:300]}"
                if not ok: break
        if wrote and ok: well, out = tests(root, env); wrong = failed(out)
        if well and ok and said is not None: return total | {"said": said, "ended": 0}
        happened = happened[-6:] + [f"Your answer number {turn + 1}, and what came of it:\n" + "\n".join(came)]
    return total | {"said": said, "ended": 1}


def shipped(root, text, model, env):
    """Claude Code as it comes, in a new session for this request."""
    c = ["claude", "-p", text, "--model", model, "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence", "--output-format", "stream-json", "--verbose", "--allowedTools", *run.ALLOWED, *ALSO]
    p = subprocess.run(c, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1800); return run.counted(p.stdout, p.stderr) | {"ended": 0}


def main(way, model, out, build, many="12", first="0"):
    some = random.Random(9).sample(faults(), len(faults()))[int(first):int(first) + int(many)]
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")} | {"CARGO_TARGET_DIR": build, "CARGO_BUILD_JOBS": "4"}
    if way == "O": env["DISABLE_PROMPT_CACHING"] = "1"   # Claude Code's own switch. No question is sent twice, so storing it would only cost more
    for fault in some:
        top, root = project(fault); before = source(root); assert not tests(root, env)[0], fault[0]   # it is built once before the clock starts, for both ways
        text = f"Something is wrong in this program: {fault[0]}. Find out where, and repair it. Don't change the tests."; start = time.time()
        each = (shipped if way == "A" else request)(root, text, model, env); seconds = round(time.time() - start)
        changed = {n: "".join(difflib.unified_diff(before.get(n, "").splitlines(True), text.splitlines(True), n=1)) for n, text in source(root).items() if before.get(n) != text}
        failing = judged(root, env); row = {"way": way, "model": model, "fault": fault[0], "right": failing == [], "failing": failing, "changed": changed, "seconds": seconds, "read": each["fresh"] + each["stored"] + each["from the cache"], **each, "room": getattr(run, "room", None)}
        with open(out, "a") as f: f.write(json.dumps(row) + "\n")
        print(json.dumps({k: row[k] for k in ("way", "fault", "right", "questions", "read", "wrote", "dollars", "seconds")}), root, flush=True); shutil.rmtree(top)


if __name__ == "__main__": control(*sys.argv[2:]) if sys.argv[1] == "control" else main(*sys.argv[1:])
