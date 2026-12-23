#!/usr/bin/env python3
"""A pattern as one text, on = "read secrets/*", measured like the formats of study 025.

    python3 study/short.py slips data/short-slips.json          every slip in the eight configurations. No model
    python3 study/short.py write RUNS.json data/short-write.json     24 requests to Claude Code and Codex, signed in
"""
import pathlib, re, sys, tomllib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "025-which-file-holds-the-form/study"))
import others, slips, write
from files import quoted

NAME = "Guidance and controls, short"; SHAPE = re.compile(r"(?:([a-z]+): )?(\*|[a-z][a-z-]*)(?: (?!-> )(.+?))?(?: -> (.+))?")


def short(p):
    """{"by": "sub", "effect": "write", "target": "src/*"} as "sub: write src/*"."""
    return (f"{p['by']}: " if "by" in p else "") + p.get("effect", "*") + (f" {p['target']}" if "target" in p else "") + (f" -> {p['result']}" if "result" in p else "")
def long(text):
    m = isinstance(text, str) and SHAPE.fullmatch(text)
    if not m: raise ValueError(f"not a pattern: {text!r}")
    return {k: v for k, v in zip(("by", "effect", "target", "result"), m.groups()) if v is not None and (k, v) != ("effect", "*")}


def to_short(items):
    return re.sub(r"(?m)^(on|after|just) = (\{.*\})$", lambda m: f"{m[1]} = {quoted(short(tomllib.loads('p = ' + m[2])['p']))}", others.to_halves(items, others.by_reader))
def from_short(text):
    found = others.halves(text, others.by_reader)
    for i in found["item"]:
        if "on" in i: i["on"] = long(i["on"])
        for k in ("after", "just"):
            if k in i.get("when", {}): i["when"][k] = long(i["when"][k])
    return found


others.add(NAME, to_short, from_short)
a = write.BY_READER; b = a.index("A pattern can have"); c = a.index("The last line")
write.EXPLAIN[NAME] = a[:b].replace("An empty pattern stands for every action.", '"*" stands for every action.') + """A pattern is one text: WHO: DID WHERE -> RESULT. Only DID is needed: what is done, one word such as read, write, send, or * for anything. WHO is model, sub or person, and is left out if nobody is named. WHERE can have * for anything. Examples: "read secrets/*", "sub: write src/*", "test -> failed*".\n""" + a[c:]


if __name__ == "__main__":
    if sys.argv[1] == "slips": pathlib.Path(sys.argv[2]).write_text("{}"); slips.main(sys.argv[2], None, NAME)
    elif sys.argv[1] == "show": print(write.request(NAME, "customer data", True)[0])
    else: write.main(sys.argv[2], sys.argv[3], NAME)
