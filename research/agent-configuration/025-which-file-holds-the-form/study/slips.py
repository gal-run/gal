#!/usr/bin/env python3
"""Makes every small slip in eight files and asks what becomes of it: python3 study/slips.py data/slips.json [EXAMPLES.json [FORMAT ...]]     The rules are in PROTOCOL.md and the amendments. No model, no chance."""
import collections, concurrent.futures as cf, itertools, json, pathlib, sys
import others  # adds the other formats to the first three
from files import CONFIGURATIONS, WRITE, read
from form import STRICT, applies, decide, left_out

STEPS = [[], [("model", "read", "test/a", "")], [("model", "read", "customers/a", "")], [("sub", "write", "src/a", "")], [("model", "test", "x", "failed 3")], [("model", "write", "a.py", "")], [("model", "load", "release", "")], [("model", "read", "x", "")] * 250, [("model", "read", "x", "")] * 700]
HISTORIES = [[{"by": b, "do": d, "target": t, "allowed": True, "result": r} for b, d, t, r in s] for s in STEPS]
DO = ("read", "write", "delete", "send", "publish", "search", "test", "load", "release", "connect"); WHERE = ("x", "secrets/a", "a.lock", "src/a", "the internal wiki", "key.pem", "work/a", "work/keys/a", "example.org")
PROBES = [(b, {"by": b, "do": d, "target": t, "text": ""}) for b in ("model", "sub", "person") for d in DO for t in WHERE]


def answers(items):
    """What is decided on each action, after each history. An item that can't be followed counts as a no."""
    ranked = [(0, i) for i in items if "on" in i]; before = [i for i in items if "on" not in i and "decide" in i["then"]]; out = []
    for h in HISTORIES:
        go = max([STRICT.index(i["then"]["decide"]) if i["then"]["decide"] in STRICT else 2 for i in before if applies(i, {}, h) is not False], default=0)  # does the loop go on at all?
        for b, e in PROBES:
            try: out.append(max(STRICT.index(decide(ranked, {}, h, e, b != "model")), 0 if b == "person" else go))
            except Exception: out.append(2)
    return bytes(out)


def shape(v):
    """What is left of a value when its words and numbers are taken out."""
    return {k: shape(x) for k, x in v.items()} if isinstance(v, dict) else [shape(x) for x in v] if isinstance(v, list) else type(v).__name__


def slips(text):
    """Every text with one slip: its kind and the text."""
    lines = text.splitlines(True)
    for n in range(len(text)):
        yield "delete a character", text[:n] + text[n + 1:]
        yield "double a character", text[:n] + text[n] + text[n:]
        if n and text[n] != text[n - 1]: yield "swap two characters", text[:n - 1] + text[n] + text[n - 1] + text[n + 1:]
        if n: yield "cut the file", text[:n]
    for n, line in enumerate(lines):
        yield "delete a line", "".join(lines[:n] + lines[n + 1:])
        yield "double a line", "".join(lines[:n] + [line] + lines[n:])
        if line.strip(): yield "move a line", "".join(lines[:n] + ["  " + line] + lines[n + 1:])
        if line.startswith("  "): yield "move a line", "".join(lines[:n] + [line[2:]] + lines[n + 1:])


def outcome(form, text, items, before, seen):
    try: found = read(form, text)
    except ValueError: return "refused"
    if found == items: return "same"
    try:
        if list(left_out([found])): return "named"
    except Exception: return "refused"  # a table where a word belongs, or the other way round
    key = json.dumps(found, sort_keys=False, default=str)
    if key not in seen:
        try: seen[key] = any(now < was for now, was in zip(answers(found), before))
        except TypeError: seen[key] = None  # a text where the loop needs a number: it stops
    if seen[key] is None: return "refused"
    return ("words" if shape(found) == shape(items) else "changed") + (", looser" if seen[key] else "")


def one(job):
    form, name = job; text = WRITE[form](CONFIGURATIONS[name]); items = read(form, text); before = answers(items); seen = {}; count = collections.defaultdict(collections.Counter); examples = {}
    for kind, slip in slips(text):
        o = outcome(form, slip, items, before, seen); count[kind][o] += 1
        if o == "changed, looser" and kind not in examples: examples[kind] = slip
    return form, name, len(text), count, examples


def main(out, keep=None, *formats):
    formats = formats or tuple(WRITE); out = pathlib.Path(out); old = json.loads(out.read_text()) if len(formats) < len(WRITE) else {}; result = {f: {"characters": 0, "slips": 0, "all": collections.Counter(), "by kind": collections.defaultdict(collections.Counter), "by configuration": {}} for f in formats}; example = {}
    with cf.ProcessPoolExecutor(14) as ex:
        for form, name, size, count, examples in ex.map(one, itertools.product(formats, CONFIGURATIONS)):
            r = result[form]; r["characters"] += size; mine = sum(count.values(), collections.Counter()); r["slips"] += sum(mine.values()); r["all"] += mine; r["by configuration"][name] = mine
            for k, c in count.items(): r["by kind"][k] += c
            for k, t in examples.items(): example.setdefault(form, {}).setdefault(k, [name, t])
    out.write_text(json.dumps({**old, "actions": len(PROBES), "histories": len(HISTORIES), **result}, indent=1) + "\n")
    if keep: pathlib.Path(keep).write_text(json.dumps(example, indent=1))
    for f, r in result.items(): print(f, r["slips"], "slips", {k: f"{v} = {100 * v / r['slips']:.1f}%" for k, v in sorted(r["all"].items())}); print("  changed, looser by kind:", {k: f"{c['changed, looser']} of {sum(c.values())}" for k, c in r["by kind"].items()})


if __name__ == "__main__": main(*sys.argv[1:])
