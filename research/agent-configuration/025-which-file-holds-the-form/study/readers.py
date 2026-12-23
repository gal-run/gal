#!/usr/bin/env python3
"""Do programs in four languages read the same file in the same way?     python3 study/readers.py BUILT data/readers.json
BUILT is a copy of study/readers in which `npm install`, `go build -o reader .` and `cargo build --release` have run; READER_RUST names the Rust program if it is elsewhere."""
import datetime, json, math, os, pathlib, subprocess, sys, tomllib
import yaml
import others
from files import CONFIGURATIONS, WRITE

TRAPS = {
    "TOML": {"a key twice": 'then.decide = "deny"\nthen.decide = "allow"\n', "a table twice": '[on]\neffect = "read"\n[on]\ntarget = "x"\n', "a braced table over two lines": 'on = { effect = "read",\n  target = "x" }\n', "a comma before the closing brace": 'on = { effect = "read", }\n', "the escape \\e": 'then.say = "\\e"\n', "a time without seconds": "at = 14:15\n", "Windows line ends in a text": "then.say = '''\r\na\r\nb'''\r\n",
             "a mark at the start (BOM)": '\ufeffthen.say = "a"\n', "a number over 2^53": "events = 9007199254740993\n", "a number over 2^63": "events = 9223372036854775808\n", "a list of mixed kinds": 'a = [1, "b"]\n', "a leading zero": "events = 010\n", "a name with an accent": 'é = "a"\n', "a comment at the end": 'then.say = "a" # why\n', "not a number": "a = nan\n", "a text without quotes": "then.decide = deny\n"},
    "JSON": {"a key twice": '{"decide": "deny", "decide": "allow"}', "a comment": '{"a": 1} // why', "a comma before the closing brace": '{"a": 1,}', "a number over 2^53": '{"a": 9007199254740993}', "a number over 2^63": '{"a": 9223372036854775808}', "a number out of range": '{"a": 1e400}', "NaN": '{"a": NaN}', "a mark at the start (BOM)": '\ufeff{"a": 1}', "half of a character": '{"a": "\\ud800"}', "a new line in a text": '{"a": "x\ny"}', "Windows line ends": '{\r\n"a": 1\r\n}'},
    "YAML": {"the word on as a name": "on:\n  effect: read\n", "the word no as a value": "then:\n  say: no\n", "the word off as a value": "a: off\n", "the letter y as a name": "y: 1\n", "a key twice": "decide: deny\ndecide: allow\n", "a leading zero": "a: 010\n", "a number like 0o10": "a: 0o10\n", "a time": "a: 12:30\n", "a line under a number": "a: 1_000\n", "a number like 1e3": "a: 1e3\n", "a date": "a: 2026-12-23\n", "a version": "a: 1.10\n", "nothing": "a: ~\n",
             "a merge": "b: &b\n  decide: deny\na:\n  <<: *b\n", "a tab before a name": "a:\n\tb: 1\n", "two documents": "a: 1\n---\na: 2\n", "a colon in a text": "a: b: c\n", "a mark at the start (BOM)": "\ufeffa: 1\n", "a number over 2^63": "a: 9223372036854775808\n", "a star at the start": "target: *.lock\n", "a hash in a text": "say: a #b\n"},
}

TRAPS["JSON with Comments"] = {**TRAPS["JSON"], "a comment inside a text": '{"a": "x // y"}', "a comment that never ends": '{"a": 1} /* why', "a name without quotes": '{a: 1}'}
WRITE["YAML as people write it"] = lambda items: WRITE["YAML"](items).replace("'on':", "on:")  # the writer puts on in quotes, and people don't


def plain(v):
    if isinstance(v, dict): return {k if isinstance(k, str) else json.dumps(k, default=str): plain(x) for k, x in v.items()}
    if isinstance(v, list): return [plain(x) for x in v]
    if isinstance(v, (datetime.date, datetime.time)): return {"date": True}
    if isinstance(v, float): return {"number": str(v).lower()} if not math.isfinite(v) else int(v) if v.is_integer() else v  # 1.0 and 1 count as the same
    return v


def in_python(form, text):
    name, read = {"TOML": ("tomllib", tomllib.loads), "JSON": ("json", json.loads), "YAML": ("PyYAML", yaml.safe_load), "JSON with Comments": ("a comment is a space, then json", others.commented)}[form]
    try: return {name: {"value": plain(read(text))}}
    except (ValueError, yaml.YAMLError): return {name: {"refused": True}}


def main(built, out):
    cases = [(form, "configuration", name, WRITE[form](items)) for form in TRAPS for name, items in CONFIGURATIONS.items()] + [("YAML", "as people write it", name, WRITE["YAML as people write it"](items)) for name, items in CONFIGURATIONS.items()] + [(f, "trap", name, t) for f, some in TRAPS.items() for name, t in some.items()]
    lines = "".join(json.dumps({"format": f, "text": t}) + "\n" for f, _, _, t in cases); built = pathlib.Path(built); rust = os.environ.get("READER_RUST", str(built / "rust/target/release/reader")); got = [in_python(f, t) for f, _, _, t in cases]
    for c in (["node", str(built / "js/reader.js")], [str(built / "go/reader")], [rust]):
        answers = subprocess.run(c, input=lines, capture_output=True, text=True, check=True).stdout.splitlines(); assert len(answers) == len(cases), c
        for g, a in zip(got, answers): g.update(json.loads(a))
    rows = [{"format": f, "kind": k, "name": n, "agree": len({json.dumps(plain(v), sort_keys=True) for v in g.values()}) == 1, "readers": g} for (f, k, n, _), g in zip(cases, got)]
    for r in rows:
        if r["kind"] == "configuration" and r["agree"]: r["right"] = next(iter(r["readers"].values())) == {"value": {"item": CONFIGURATIONS[r["name"]]}}; del r["readers"]
    pathlib.Path(out).write_text(json.dumps(rows, indent=1) + "\n")
    for f in TRAPS:
        mine = [r for r in rows if r["format"] == f]; print(f, "own files read alike and right:", sum(r.get("right", False) for r in mine if r["kind"] == "configuration"), "of 8; traps read alike:", sum(r["agree"] for r in mine if r["kind"] == "trap"), "of", sum(r["kind"] == "trap" for r in mine), *(["; as people write it:", sum(r["agree"] for r in mine if r["kind"] == "as people write it"), "of 8 alike"] if f == "YAML" else []))
        for r in mine:
            if not r["agree"]: print("   differ:", r["name"], {k: "refused" if "refused" in v else json.dumps(v["value"], ensure_ascii=True)[:60] for k, v in r["readers"].items()})


if __name__ == "__main__": main(*sys.argv[1:])
