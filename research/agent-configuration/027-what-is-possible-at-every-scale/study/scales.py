#!/usr/bin/env python3
"""The same rule on every scale, and how much of a file is content: python3 study/scales.py data/scales.json     Needs tiktoken (it fetches the word list of o200k_base once) and what ../025-which-file-holds-the-form needs."""
import json, math, pathlib, sys
import tiktoken
HERE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(HERE.parent / "025-which-file-holds-the-form/study"))
import others  # adds the other formats
from files import CONFIGURATIONS, WRITE
K, T = 1.380649e-23, 300; BIT = K * T * math.log(2)  # joules to erase one bit at 300 K
WORDS = "Never read a file in the folder secrets."; PARAMETERS = 1e11  # our assumption: the makers don't publish the size of their models
UNIVERSE = 1e120  # operations, Lloyd 2002


def content(v):
    """The characters that somebody chose: texts, names of settings and numbers. Not the words of the form."""
    if isinstance(v, dict): return sum(content(x) for x in v.values())
    return sum(map(content, v)) if isinstance(v, list) else len(str(v))
def of_item(i): return content({k: x for k, x in i.items() if k != "then"}) + sum(content(x) + (sum(map(len, x)) if w == "set" else 0) if w != "decide" else 0 for w, x in i["then"].items())


def choices(i):
    """The bits that the structure of an item needs if everybody knows the form: which condition, which parts of a pattern, which word, which decision."""
    bits = math.log2(5) + 1 + math.log2(5) + (math.log2(3) if "decide" in i["then"] else 0)  # no condition or one of four; on or not; one of five words
    return bits + 4 * len(i.get("when", {}).keys() & {"after", "just"}) + (3 if "on" in i else 0)  # one bit for each part of a pattern: is it there? An action has no result yet


def main(out):
    m = json.loads((HERE / "data/machine.json").read_text()); tokens = len(tiktoken.get_encoding("o200k_base").encode(WORDS)); ops = 2 * PARAMETERS * tokens
    items = [i for c in CONFIGURATIONS.values() for i in c]; inside = sum(map(of_item, items)); bits = sum(map(choices, items))
    files = {f: sum(len(w(c)) for c in CONFIGURATIONS.values()) for f, w in WRITE.items() if f in ("Guidance and controls, by reader", "TOML", "YAML", "JSON", "KDL", "XML", "HCL", "HOCON", "Amazon Ion")}
    r = {"the rule in words": WORDS, "tokens": tokens, "parameters, assumed": PARAMETERS, "operations to read it once": ops, "instructions of the compiled rule": m["one rule"]["instructions"], "times as many": ops / m["one rule"]["instructions"],
         "energy to erase one bit, joules": BIT, "bits in a file that has more contents than the universe has made operations": math.ceil(math.log2(UNIVERSE)), "in bytes": math.ceil(math.log2(UNIVERSE) / 8),
         "items": len(items), "characters of content": inside, "bits for the choices": round(bits), "bits for the choices, each item": round(bits / len(items), 1), "characters": files, "share of content, percent": {f: round(100 * inside / n, 1) for f, n in files.items()},
         "characters around the content, each item": {f: round((n - inside) / len(items), 1) for f, n in files.items()}, "of them reach the model": 0}
    pathlib.Path(out).write_text(json.dumps(r, indent=1) + "\n"); print(json.dumps(r, indent=1))


if __name__ == "__main__": main(sys.argv[1])
