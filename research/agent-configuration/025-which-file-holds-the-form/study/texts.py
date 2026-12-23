#!/usr/bin/env python3
"""How many real instruction files can stand in a file of each format as they are?     python3 study/texts.py RAW data/texts.json     Needs PyYAML, ckdl and amazon.ion.
RAW is the folder with the projects' texts of study 014. It stays private: only counts are written."""
import json, pathlib, re, sys, tomllib
import amazon.ion.simpleion as ion, ckdl, yaml


def in_toml(t):
    """Between three quotes that change nothing. The reader drops the first new line."""
    return f"then.say = '''\n{t}'''\n"
def in_yaml(t):
    """A block, moved by two spaces."""
    tail = "+" if t.endswith("\n\n") or not t.strip("\n") else "" if t.endswith("\n") else "-"
    return f"then:\n  say: |2{tail}\n" + "".join("    " + l if l.strip("\n") else l for l in t.splitlines(True)) + ("" if t.endswith("\n") else "\n")
def in_json(t):
    """Nothing changed between two quotes."""
    return '{"then": {"say": "' + t + '"}}'
def in_kdl(t):
    """Raw, between three quotes with enough hashes. The last line end belongs to the format."""
    n = "#" * (max(map(len, re.findall('"""(#+)', t)), default=0) + 1); return f'then say={n}"""\n{t}\n"""{n}\n'
def in_ion(t):
    """Between three quotes that let a backslash speak."""
    return f"{{then: {{say: '''{t}'''}}}}"
WAYS = {"TOML": (in_toml, tomllib.loads), "YAML": (in_yaml, yaml.safe_load), "JSON": (in_json, json.loads), "KDL": (in_kdl, lambda x: {"then": dict(ckdl.parse(x).nodes[0].properties)}), "Amazon Ion": (in_ion, ion.loads)}


def stands(form, text):
    write, read = WAYS[form]
    try: return read(write(text))["then"]["say"] == text
    except Exception: return False


def main(raw, out):
    texts = [t for f in ("popular.json", "ordinary.json") for p in json.loads((pathlib.Path(raw) / f).read_text()) for t in p["texts"].values() if isinstance(t, str) and t.strip()]
    r = {"texts": len(texts), "stand as they are": {f: sum(stands(f, t) for t in texts) for f in WAYS}, "with Windows line ends": sum("\r" in t for t in texts), "with three single quotes": sum("'''" in t for t in texts)}
    bad = [t for t in texts if not stands("TOML", t)]; r["not in TOML"] = {"Windows line ends": sum("\r" in t for t in bad), "three single quotes": sum("'''" in t for t in bad), "other": sum("\r" not in t and "'''" not in t for t in bad)}
    pathlib.Path(out).write_text(json.dumps(r, indent=1) + "\n"); print(json.dumps(r, indent=1))


if __name__ == "__main__": main(*sys.argv[1:])
