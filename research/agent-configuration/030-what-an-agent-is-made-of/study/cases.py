"""Four ways to keep what happened, in every use case of the protocol: uv run --no-project --with "atif[pydantic]==2.0.0" --with jsonschema python study/cases.py SCHEMAS

Each case does the thing itself: it starts processes, cuts files, uses git and takes rights away. SCHEMAS is the folder with ATIF's three published schemas
(atif2.json, atif2-common.json and atif2-actions.json). It writes data/cases.json. U1 is measured with the product, in study/speed.py.
"""
import datetime
import fcntl
import json
import multiprocessing
import os
import pathlib
import random
import subprocess
import sys
import tempfile
import tomllib

HERE = pathlib.Path(__file__).resolve().parent.parent
RULES = '[[control]]\non = { effect = "read", target = "secrets/*" }\ndecide = "deny"\n\n'
NEW = '[[control]]\nafter = { effect = "read", target = "customers/*" }\non = { effect = "run" }\ndecide = "ask"\n\n'
END = "[end]\n"


def event(n, **more):
    return {"by": "model", "effect": "run", "target": f"make part-{n}", "allowed": True, **more}


def toml(value):
    """TOML takes the text of JSON when nothing but a delete sign is written in another way."""
    return json.dumps(value, ensure_ascii=False).replace("\x7f", "\\u007f")


def block(e):
    return "[[query]]\n" + "".join(f"{k} = {toml(v)}\n" for k, v in e.items()) + "\n"


def from_toml(text):
    found = tomllib.loads(text).get("query", [])
    # The last word of each entry has to be there, or the entry was cut.
    assert all("allowed" in q for q in found), "an entry was cut"
    return found


class OneFile:
    name = "one file"

    def __init__(self, project, home, session="one"):
        self.rules = self.path = project / ".agents/rules.gal"
        self.session = session

    def add(self, events):
        with open(str(self.path) + ".lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            text = self.path.read_text()
            assert text.endswith(END)
            new = text[: -len(END)] + "".join(block({"session": self.session, **e}) for e in events) + END
            beside = self.path.with_suffix(f".{os.getpid()}")
            beside.write_text(new)
            beside.replace(self.path)

    def read(self, text=None):
        text = self.path.read_text() if text is None else text
        assert "end" in tomllib.loads(text), "the end is missing"
        return [{k: v for k, v in q.items() if k != "session"} for q in from_toml(text) if q["session"] == self.session]


class Added:
    """A file of its own for each session, outside the project. Every step is added at its end in one write."""

    def __init__(self, project, home, session="one"):
        self.rules, self.path = project / ".agents/rules.gal", home / f"history/{session}{self.ending}"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.session = session

    def add(self, events):
        first = not self.path.exists()
        with open(self.path, "ab", buffering=0) as f:
            f.write(((self.start() if first else "") + "".join(map(self.line, events))).encode())

    def start(self):
        return ""

    def read(self, text=None):
        text = self.path.read_text() if text is None else text
        assert text.endswith("\n") or not text, "the last line was cut"
        return self.events(text)


class Blocks(Added):
    name, ending = "two files, one form", ".gal"
    line = staticmethod(block)

    def events(self, text):
        return from_toml(text)


class Lines(Added):
    name, ending = "two files, lines", ".jsonl"

    def line(self, e):
        return json.dumps(e, separators=(",", ":")) + "\n"

    def events(self, text):
        return [json.loads(line) for line in text.split("\n") if line]


class Atif(Added):
    """Our words in the fields that ATIF 2.0 defines: the effect and the target are its `canonical` action, who did it is the type of the action and its trajectory, what a
    control decided is its `approval`, and a part of an action names the action that it belongs to."""
    name, ending = "two files, ATIF", ".atif-e.jsonl"
    WORDS = {"read": ("file_read", "path"), "write": ("file_write", "path"), "run": ("shell_command", "command"), "connect": ("web_fetch", "url"), "load": ("skill_activate", "skill_name"), "search": ("search", "query")}
    BY = {"model": ("tool", "main"), "sub": ("tool", "helper"), "harness": ("system", "main"), "person": ("user_interaction", "main")}
    OWN = False

    def start(self):
        return json.dumps({"type": "meta", "meta": {"schema_version": "ATIF-v2.0", "document_type": "events"}}) + "\n"

    def line(self, e):
        name = f"{os.getpid()}-{random.getrandbits(48):x}"
        kind, who = self.BY[e["by"]]
        action = {"action_id": name, "type": kind, "name": e["effect"], "approval": {"decision": "approved" if e["allowed"] else "rejected", "authority": "policy"}}
        if e["effect"] in self.WORDS:
            what, field = self.WORDS[e["effect"]]
            action["canonical"] = {"type": what, what: {field: e["target"]} if "target" in e else {}}
        elif "target" in e:
            action["arguments"] = {"target": e["target"]}
        if "result" in e:
            action["output"] = [{"type": "text", "text": e["result"]}]
        if e.get("part"):
            action["parent_action_id"] = name + "-whole"
        if self.OWN:
            action["extensions"] = {"run.gal": e}
        now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        return json.dumps({"type": "event", "session_id": self.session, "trajectory_id": who, "event": {"event_id": name, "timestamp": now, "action": action}}) + "\n"

    def events(self, text):
        out, back = [], {both: by for by, both in self.BY.items()}
        for row in (json.loads(line) for line in text.split("\n") if line):
            if row["type"] != "event":
                continue
            action = row["event"]["action"]
            if self.OWN:
                out.append(action["extensions"]["run.gal"])
                continue
            e = {"by": back[action["type"], row["trajectory_id"]], "effect": action["name"], "allowed": action["approval"]["decision"] == "approved"}
            place = action["canonical"][action["canonical"]["type"]].get(self.WORDS[e["effect"]][1]) if "canonical" in action else action.get("arguments", {}).get("target")
            e |= {"target": place} if place is not None else {}
            e |= {"result": action["output"][0]["text"]} if "output" in action else {}
            e |= {"part": True} if "parent_action_id" in action else {}
            out.append(e)
        return out


class AtifAndOurs(Atif):
    OWN = True


WAYS = [OneFile, Blocks, Lines, Atif]


def place(folder, way, session="one", rules=RULES + END):
    project, home = pathlib.Path(folder, "shop"), pathlib.Path(folder, "home")
    (project / ".agents").mkdir(parents=True, exist_ok=True)
    home.mkdir(exist_ok=True)
    if not (project / ".agents/rules.gal").exists():
        (project / ".agents/rules.gal").write_text(rules)
    return way(project, home, session)


def work(folder, way, who):
    kept = place(folder, way)
    for n in range(50):
        kept.add([event(f"{who}-{n}")])


def u2(folder, way):
    place(folder, way).add([event("first")])
    all_ = [multiprocessing.Process(target=work, args=(folder, way, who)) for who in range(8)]
    [p.start() for p in all_]
    [p.join() for p in all_]
    found = place(folder, way).read()
    return len(found) == 401 and len({e["target"] for e in found}) == 401, f"{len(found)} of 401 steps from 8 programs at once"


def u3(folder, way):
    kept = place(folder, way)
    before, last = [event(1), event(2)], event(3, allowed=False)
    kept.add(before)
    size = len(kept.path.read_bytes())
    kept.add([last])
    whole, start = kept.path.read_bytes(), 0 if way is OneFile else size
    noticed = missing = wrong = 0
    for end in range(start, len(whole)):
        try:
            found = kept.read(whole[:end].decode())
            missing, wrong = missing + (found == before), wrong + (found not in (before, before + [last]))
        except (AssertionError, ValueError, KeyError):
            noticed += 1
    return wrong == 0, f"{len(whole) - start} places to stop: {noticed} noticed, {missing} as if the step had not begun, {wrong} read as something else"


def u4(folder, way):
    kept = place(folder, way)
    kept.add([event(1)])
    open_in_editor = kept.rules.read_text()
    kept.add([event(2), event(3)])
    kept.rules.write_text(NEW + open_in_editor)
    steps, rule = len(kept.read()), "customers" in kept.rules.read_text()
    return steps == 3 and rule, f"{steps} of 3 steps are left, the edit is {'there' if rule else 'lost'}"


def u5(folder, way):
    kept = place(folder, way)
    notes = kept.rules if way is OneFile else kept.rules.parent.parent / "MEMORY.md"
    # The agent has the right to write its notes, so it can write anything into that file.
    notes.write_text('note = "The tests need the database."\n' + END)
    safe = "secrets/*" in kept.rules.read_text()
    return safe, "the rules are as before" if safe else "the rule on secrets is gone"


def u6(folder, way):
    kept, rng = place(folder, way), random.Random(26)
    parts = ['"', "\\", "\n", "\r", "\t", "[[control]]", "[end]", "decide = \"allow\"", "\x00", "\x7f", "\u2028", "é", "😀", "'''", '"""', "#", " ", "x"]
    texts = ["".join(rng.choices(parts, k=8)) for _ in range(1000)]
    kept.add([event(0, target=t) for t in texts])
    same = [e["target"] for e in kept.read()] == texts and len(tomllib.loads(kept.rules.read_text())["control"]) == 1
    return same, "1,000 strange texts came back as they were" if same else "a text was read as something else"


def git(folder, *args):
    return subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@example.org", *args], cwd=folder, capture_output=True, text=True)


def u7(folder, way):
    one = place(folder, way)
    shop = one.rules.parent.parent
    (shop / ".gitignore").write_text("*.lock\n")
    git(shop, "init", "-q", "-b", "main"), git(shop, "add", "-A"), git(shop, "commit", "-qm", "start")
    other = pathlib.Path(folder, "other")
    (other / "home").mkdir(parents=True)
    git(folder, "clone", "-q", str(shop), str(other / "shop"))
    two = way(other / "shop", other / "home", "two")
    changed = 0
    for kept, who in ((one, "a"), (two, "b")):
        kept.add([event(f"{who}-{n}") for n in range(10)])
        folder_ = kept.rules.parent.parent
        changed += sum(int(line.split("\t")[0]) for line in git(folder_, "diff", "--numstat").stdout.splitlines())
        git(folder_, "add", "-A"), git(folder_, "commit", "-qm", who)
    pulled = git(other / "shop", "pull", "--no-rebase", "-q", "origin", "main")
    return pulled.returncode == 0, f"{changed} changed lines after 20 steps, and {'no conflict' if pulled.returncode == 0 else 'a conflict'}"


def u8(folder, way):
    kept = place(folder, way)
    shop = kept.rules.parent.parent
    kept.add([event(0, target=":".join(("curl -u bob", "hunter2 https://example.org")))])
    git(shop, "init", "-q"), git(shop, "add", "-A"), git(shop, "commit", "-qm", "x")
    found = bool(git(shop, "grep", "hunter2", "HEAD").stdout)
    return not found, "the password is in git" if found else "git doesn't have it"


def u9(folder, way):
    one, two = place(folder, way, "one"), place(folder, way, "two")
    for n in range(20):
        (one if n % 2 else two).add([event(n)])
    ok = [e["target"] for e in one.read()] == [event(n)["target"] for n in range(1, 20, 2)] and len(two.read()) == 10
    return ok, "each has its own ten steps" if ok else "they are mixed"


def u10(folder, way):
    kept = place(folder, way)
    here = [kept.rules.parent, kept.rules.parent.parent]
    [os.chmod(p, 0o555) for p in here]
    try:
        kept.add([event(1)])
        ok = len(kept.read()) == 1
    except OSError:
        ok = False
    [os.chmod(p, 0o755) for p in here]
    return ok, "the step is kept" if ok else "the step can't be kept"


def u11(folder, way):
    kept = place(folder, way)
    kept.add([event(n) for n in range(5)])
    away = pathlib.Path(folder, "away")
    subprocess.run(["cp", "-r", str(kept.rules.parent.parent), str(away / "shop")] if away.mkdir() is None else [], check=True)
    if way is not OneFile:
        subprocess.run(["cp", "-r", str(pathlib.Path(folder, "home")), str(away / "home")], check=True)
    same = way(away / "shop", away / "home").read() == kept.read()
    return same, ("one folder to copy" if way is OneFile else "the project and one file to copy") if same else "something is lost"


def u12(folder, way):
    kept = place(folder, way)
    kept.add([event(n) for n in range(5)])
    rules, steps = kept.rules.read_text(), kept.path.read_text()
    if way is OneFile:
        return True, "it is one file already"
    if way is Blocks:
        whole = rules[: -len(END)] + steps + END
        cut = whole.index("[[query]]")
        same = (whole[:cut] + END, whole[cut: -len(END)]) == (rules, steps) and set(tomllib.loads(whole)) == {"control", "query", "end"}
        return same, "one .gal file, and apart again to the letter"
    if way is Lines:
        # The lines have the words of the format, so they can become steps of it and lines again.
        whole = rules[: -len(END)] + "".join(map(block, kept.events(steps))) + END
        cut = whole.index("[[query]]")
        same = (whole[:cut] + END, "".join(map(kept.line, from_toml(whole)))) == (rules, steps)
        return same, "one .gal file after rewriting the steps, and apart again to the letter"
    # ATIF lets everybody add a part under a name of their own.
    row = {"type": "event", "session_id": "one", "trajectory_id": "model", "event": {"event_id": "rules", "timestamp": "2026-12-23T00:00:00Z", "trajectory": {"extensions": {"run.gal": {"rules": rules}}}}}
    whole = steps + json.dumps(row) + "\n"
    *others, last = whole.splitlines(keepends=True)
    same = "".join(others) == steps and json.loads(last)["event"]["trajectory"]["extensions"]["run.gal"]["rules"] == rules
    return same and valid(whole), "one ATIF file with the rules under run.gal, apart again to the letter, and valid"


def u13(folder, way):
    kept = place(folder, way)
    kept.add([event(0, effect="read", target="customers/a.csv")])
    text = kept.rules.read_text()
    kept.rules.write_text(NEW + text)
    seen = any(e["effect"] == "read" and e["target"].startswith("customers/") for e in kept.read())
    return seen, "the new rule finds the step from before it"


def valid(text):
    import jsonschema
    import referencing
    load = lambda name: json.loads(pathlib.Path(sys.argv[1], name).read_text())
    top, common, actions = load("atif2.json"), load("atif2-common.json"), load("atif2-actions.json")
    registry = referencing.Registry()
    for uri, d in (("atif-record.schema.json", top), ("common-defs.schema.json", common), ("canonical-actions.schema.json", actions)):
        resource = referencing.Resource.from_contents(d)
        registry = registry.with_resource(uri, resource)
        registry = registry.with_resource(d["$id"], resource) if "$id" in d else registry
    check = jsonschema.Draft202012Validator(top, registry=registry)
    return all(check.is_valid(json.loads(line)) for line in text.splitlines())


def u14(folder, way):
    kept = place(folder, way)
    kept.add([event(1), event(2, effect="read", target="docs/a.md"), event(3, allowed=False)])
    if way is not Atif:
        return False, "no other tool knows these words"
    import atif
    found = atif.load_trajectories(str(kept.path))
    text = json.dumps(found, default=lambda o: o.to_dict() if hasattr(o, "to_dict") else getattr(o, "__dict__", str(o)))
    ok = valid(kept.path.read_text()) and all(w in text for w in ("make part-1", "docs/a.md", "rejected"))
    return ok, f"valid by its published schema, and its own reader (atif {atif.__version__}) gives all three steps back"


def proved():
    """The histories of the 4,000 cases whose answers were worked out by the proved programs, with the words of the format."""
    folder = HERE.parent.parent.parent / "products/gal/cli/tests/data"
    cases = [c for name in ("form-cases", "form-parts") for c in json.loads((folder / f"{name}.json").read_text())["cases"]]
    rename = lambda e: {("effect" if k == "do" else k): v for k, v in e.items() if not (k == "part" and not v)}
    return [[rename(e) for e in c["history"]] for c in cases]


def same_events(folder, way):
    wrong, all_ = 0, proved()
    kept = place(folder, way)
    for history in all_:
        text = kept.start() + "".join(map(kept.line, history)) if way is not OneFile else RULES + "".join(block({"session": "one", **e}) for e in history) + END
        wrong += kept.read(text) != history
    return wrong, len(all_), sum(map(len, all_))


def e1(folder, way):
    wrong, cases, events = same_events(folder, AtifAndOurs if way is Atif else way)
    return wrong == 0, f"{cases - wrong:,} of {cases:,} histories with {events:,} events are the same" + (", with our words under run.gal" if way is Atif else "")


def e2(folder, way):
    wrong, cases, _ = same_events(folder, way)
    return wrong == 0, f"{cases - wrong:,} of {cases:,} histories are the same"


def e4(folder, way):
    kept = place(folder, way)
    kept.add([event(1)])
    words = {"by", "effect", "target", "result", "allowed", "part", "session"}
    if way is Atif:
        found = set()
        def walk(v):
            if isinstance(v, dict):
                found.update(v), [walk(x) for x in v.values()]
        walk(json.loads(kept.path.read_text().splitlines()[-1]))
        shared = found & words
        return found <= words, f"{len(found)} names in one event, of which a rule knows {len(shared)}"
    found = set(tomllib.loads(kept.path.read_text())["query"][0] if way is not Lines else json.loads(kept.path.read_text()))
    rule = "[[control]]\non = { " + ", ".join(f"{k} = {toml(v)}" for k, v in kept.read()[0].items() if k in ("effect", "target")) + ' }\ndecide = "deny"\n'
    return found <= words and tomllib.loads(rule)["control"][0]["on"]["target"] == "make part-1", f"{len(found)} names in one event, and a rule knows all"


def c1(folder, way):
    kept, short = place(folder, way), {"by": "harness", "effect": "compact", "allowed": True}
    kept.add([event(1), short, event(2)])
    return kept.read()[1] == short and (way is not Atif or valid(kept.path.read_text())), "a step says that the context was shortened"


def c2(folder, way):
    return way is Atif, "it has fields for tokens and cost" if way is Atif else "the format has no word for tokens or cost"


CASES = {"U2": u2, "U3": u3, "U4": u4, "U5": u5, "U6": u6, "U7": u7, "U8": u8, "U9": u9, "U10": u10, "U11": u11, "U12": u12, "U13": u13, "U14": u14, "E1": e1, "E2": e2, "E4": e4, "C1": c1, "C2": c2}


def main():
    out = {}
    for name, case in CASES.items():
        out[name] = {}
        for way in WAYS:
            with tempfile.TemporaryDirectory() as folder:
                ok, what = case(folder, way)
            out[name][way.name] = {"passes": bool(ok), "what": what}
            print(f"{name:4} {way.name:20} {'yes' if ok else 'NO ':4} {what}", flush=True)
    (HERE / "data/cases.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
