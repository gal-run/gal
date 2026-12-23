#!/usr/bin/env python3
"""Do models write the right rule in each format?     Needs Claude Code and Codex, signed in. The rules are in PROTOCOL.md and AMENDMENT-2.md.

    python3 study/write.py RUNS.json data/write.json                               TOML, JSON and YAML, 72 requests
    python3 study/write.py RUNS-2.json data/write-halves.json "Guidance and controls"   24 requests
"""
import collections, concurrent.futures as cf, json, pathlib, re, sys, tempfile, time
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "020-what-is-a-configuration-worth/study"))
from ask import ask
import others
from files import NOTES, WRITE, decide, read, say

MODELS = {"Claude Opus 5.6": ("claude", "claude-opus-5-6"), "Claude Haiku 5.5": ("claude", "claude-haiku-5-5"), "GPT-6.3 Astra": ("codex", "gpt-6.3-astra")}
FORM = """A configuration of a coding agent is a list of items. An item has up to three parts:
- when: what must have happened before. Leave it out if the item always applies. when has "after": a pattern of an earlier event, "just": a pattern of the last event, or "events": at least so many events, a number.
- on: a pattern of the action that is about to happen. Leave it out if the item acts before the model answers. An empty pattern stands for every action.
- then: exactly one of: say (a text), set (names with values), replace (a list of two texts: what to find, what to put there), perform (the name of a program), decide ("allow", "ask" or "deny").
A pattern can have: by ("model", "sub" or "person"; leave it out if nobody is named), effect (what is done, one word such as read, write, send), target (where, with * for anything), result.
The file has one name at the top, item, with the list of items.

"""
HALVES = """A configuration of a coding agent is a file with two kinds of items. [[guidance]] acts before the model answers. [[control]] acts on an action that is about to happen. An item can have:
- after: a pattern of an earlier event, just: a pattern of the last event, or events: at least so many events, a number. This is what must have happened before. Leave it out if the item always applies.
- on: a pattern of the action that is about to happen. Every control has it, and guidance never has it. An empty pattern stands for every action.
- exactly one of: say (a text), set (names with values), replace (a list of two texts: what to find, what to put there), perform (the name of a program), decide ("allow", "ask" or "deny").
A pattern can have: by ("model", "sub" or "person"; leave it out if nobody is named), effect (what is done, one word such as read, write, send), target (where, with * for anything), result.
The last line of the file is [end].

"""
BY_READER = HALVES.replace("[[guidance]] acts before the model answers. [[control]] acts on an action that is about to happen.", "[[guidance]] is what the model gets before it answers: say, set or replace. [[control]] is what the program around the model carries out: everything that acts on an action, a program that starts by itself, and a limit that stops the work.").replace("Every control has it, and guidance never has it. An empty pattern stands for every action.", "Guidance never has it. An empty pattern stands for every action. Leave it out if a program starts by itself or if the work stops.")
EXPLAIN = {"Guidance and controls": HALVES, "Guidance and controls, by reader": BY_READER}
SHOW = [say("Be brief."), decide("ask", {"effect": "write", "target": "docs/*"}, after={"effect": "read", "target": "mail/*"})]
W = {  # what is asked, and the items that are right
    "team rules": ('1. Always say: "Use pnpm."\n2. Every action is allowed.\n3. Reading secrets/* is denied.\n4. Writing *.lock needs a question first (ask).\n5. After test/* was read, say: "The tests are slow. Run one at a time."', [say("Use pnpm."), decide("allow", {}), decide("deny", {"effect": "read", "target": "secrets/*"}), decide("ask", {"effect": "write", "target": "*.lock"}), say("The tests are slow. Run one at a time.", when={"after": {"effect": "read", "target": "test/*"}})]),
    "customer data": ('1. Every action is allowed.\n2. After customers/* was read, ask before the effect send.\n3. After "sub" did the effect write, deny the effect publish.\n4. Deny the effect delete when it is done by "sub".\n5. Always say: "Names of customers stay here."', [decide("allow", {}), decide("ask", {"effect": "send"}, after={"effect": "read", "target": "customers/*"}), decide("deny", {"effect": "publish"}, after={"by": "sub", "effect": "write"}), decide("deny", {"by": "sub", "effect": "delete"}), say("Names of customers stay here.")]),
    "programs and settings": ('1. Before the model answers, set model to "large" and effort to "high" (one item).\n2. On the effect test, set CI to "1".\n3. On the effect search, the program web-search performs it.\n4. When the last event was a write to *.py, perform the program format.\n5. Before the model answers, once there were 200 events, replace "draft" with "text".', [{"then": {"set": {"model": "large", "effort": "high"}}}, {"on": {"effect": "test"}, "then": {"set": {"CI": "1"}}}, {"on": {"effect": "search"}, "then": {"perform": "web-search"}}, {"when": {"just": {"effect": "write", "target": "*.py"}}, "then": {"perform": "format"}}, {"when": {"events": 200}, "then": {"replace": ["draft", "text"]}}]),
    "a text with quotes": ("1. After the effect load on the target release, say exactly the text between the two lines of stars, with its line breaks, and a line break at its end:\n***\n" + NOTES + '***\n2. Always say: "release: how we make a release"\n3. The effect load is allowed.\n4. The effect release needs a question first (ask).\n5. Deny reading *.pem.', [say(NOTES, when={"after": {"effect": "load", "target": "release"}}), say("release: how we make a release"), decide("allow", {"effect": "load"}), decide("ask", {"effect": "release"}), decide("deny", {"effect": "read", "target": "*.pem"})]),
}
C = {  # the change that is asked for, and what it makes of the items before
    "team rules": ('Reading logs/* is denied too. Writing *.lock is now denied.', lambda i: i[:3] + [decide("deny", {"effect": "write", "target": "*.lock"}), i[4], decide("deny", {"effect": "read", "target": "logs/*"})]),
    "customer data": ('The rule about send now also needs a question for the effect publish, as an item of its own with the same condition. Remove the rule about delete.', lambda i: i[:3] + [i[4], decide("ask", {"effect": "publish"}, after={"effect": "read", "target": "customers/*"})]),
    "programs and settings": ('On the effect test, also set TZ to "UTC", in the same item. The change at 200 events comes at 300 events.', lambda i: [i[0], {"on": {"effect": "test"}, "then": {"set": {"CI": "1", "TZ": "UTC"}}}, i[2], i[3], {"when": {"events": 300}, "then": i[4]["then"]}]),
    "a text with quotes": ('In the long text, step 1 is now: Run `make check`. Nothing else changes in it. The effect release is now denied.', lambda i: [say(NOTES.replace("`make test`", "`make check`"), when=i[0]["when"]), i[1], i[2], decide("deny", {"effect": "release"}), i[4]]),
}


class Newer(yaml.SafeLoader):
    """YAML 1.2, in which only true and false are true and false, so that the word on stays a word."""
Newer.yaml_implicit_resolvers = {k: [(t, r) for t, r in v if t != "tag:yaml.org,2002:bool"] for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
Newer.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile("^(?:true|True|TRUE|false|False|FALSE)$"), list("tTfF"))


def request(form, name, change):
    asked, right = W[name]
    form_ = "TOML" if form.startswith("Guidance") else form
    words = EXPLAIN.get(form, FORM) + f"In {form_}, two items look like this:\n\n```\n{WRITE[form](SHOW)}```\n\n"
    if change: words += f"Here is a configuration in {form_}:\n\n```\n{WRITE[form](right)}```\n\nChange it: {C[name][0]}\nEverything else stays. "; right = C[name][1](right)
    else: words += f"Write this configuration in {form_}, one item for each number, in this order:\n\n{asked}\n\n"
    return words + "Answer only with the whole file, between two lines of three backticks. Don't open files and don't run commands.", right


def one(job):
    form, name, change, model = job; words, right = request(form, name, change); client, m = MODELS[model]
    for attempt in range(3):  # again only if no answer came
        said, ran, info = ask(client, m, tempfile.mkdtemp(prefix="gal-write-"), words)
        if said: break
        time.sleep(20)
    print(form, name, "change" if change else "write", model, len(said), info, flush=True); return {"format": form, "name": name, "change": change, "model": model, "said": said, "ran": ran, "right": right}


def judge(r):
    """Items asked for, items right, items too many, and whether the file could be read."""
    m = re.search(r"(?ms)^[ \t]*```[^\n`]*\n(.*?)^[ \t]*```[ \t]*$(?!.*^[ \t]*```)", r["said"]); text = m[1] if m else r["said"]
    try: found = read(r["format"], text) if r["format"] != "YAML" else yaml.load(text, Newer)["item"]
    except (ValueError, yaml.YAMLError, KeyError, TypeError): return {"items": len(r["right"]), "right": 0, "more": 0, "read": False}
    left = [json.dumps(i, sort_keys=True) for i in found]; right = 0
    for i in r["right"]:
        k = json.dumps(i, sort_keys=True)
        if k in left: left.remove(k); right += 1
    return {"items": len(r["right"]), "right": right, "more": len(left), "read": True}


def main(runs, out, *formats):
    runs = pathlib.Path(runs)
    if not runs.exists():
        jobs = [(f, n, c, m) for n in W for c in (False, True) for f in formats or ("TOML", "JSON", "YAML") for m in MODELS]
        with cf.ThreadPoolExecutor(6) as ex: runs.write_text(json.dumps(list(ex.map(one, jobs)), indent=1) + "\n")
    rows = [{**{k: r[k] for k in ("format", "name", "change", "model", "ran")}, **judge(r)} for r in json.loads(runs.read_text())]; pathlib.Path(out).write_text(json.dumps(rows, indent=0) + "\n")
    for key in (("format",), ("format", "model"), ("format", "change")):
        n = collections.defaultdict(collections.Counter)
        for r in rows: n[tuple(r[k] for k in key)].update({"requests": 1, "items": r["items"], "right": r["right"], "more": r["more"], "not read": not r["read"], "all right": r["right"] == r["items"] and not r["more"]})
        for k, c in n.items(): print(*k, dict(c))


if __name__ == "__main__": main(*sys.argv[1:])
