#!/usr/bin/env python3
"""Takes every format that GitHub recognizes through the five questions of AMENDMENT-2.md:  python3 study/formats.py languages.yml data/formats.json     Needs PyYAML and the network."""
import collections, concurrent.futures as cf, datetime, json, pathlib, sys, urllib.request
import yaml

# Question 1. GitHub sorts its languages into programming, data, markup and prose. These are made for data or settings in general. Every other one is a program, a page, a drawing, a table, a schema, or belongs to one trade or one program.
GENERAL = ["CSON", "Dotenv", "HOCON", "INI", "JSON", "JSON with Comments", "JSON5", "Java Properties", "KDL", "MiniYAML", "NEON", "Object Data Instance Notation", "OpenStep Property List", "Pickle", "Protocol Buffer Text Format", "RON", "Record Jar", "STON", "TOML", "Valve Data Format", "XML", "XML Property List", "YAML", "edn"]
PROGRAMS = ["CUE", "Dhall", "HCL", "Jsonnet", "KCL", "Nickel", "Nix", "Pkl", "Starlark", "Lua"]  # GitHub calls them programming languages, and people write settings in them
ADDED = ["Hjson", "NestedText", "StrictYAML", "TOON", "Amazon Ion", "libconfig", "SDLang", "MAML"]  # not known to GitHub, found by a search for configuration languages
TEXTS = ["Markdown", "AsciiDoc", "reStructuredText", "Org", "Text"]  # for texts, and not for rules
LEAVES = {  # where a general format leaves, and why. The others go on to question 5
    "Dotenv": (2, "names with one value, nothing inside another"), "INI": (2, "one level of sections, and no common description"), "Java Properties": (2, "names with one value"), "Record Jar": (2, "names with one value"), "Valve Data Format": (2, "no lists"), "NestedText": (2, "every value is a text, no numbers"), "StrictYAML": (2, "every value is a text until a program says otherwise"), "XML": (2, "every value is a text until a program says otherwise"),
    "Pickle": (3, "reading it can run a program"), "CUE": (3, "has to be evaluated"), "Dhall": (3, "has to be evaluated, and can fetch from the network"), "Jsonnet": (3, "a program that may not end"), "KCL": (3, "a program"), "Nickel": (3, "a program that may not end"), "Nix": (3, "a program that may not end"), "Pkl": (3, "a program that may not end"), "Starlark": (3, "a program, though it always ends"), "Lua": (3, "a program that may not end"),
    "JSON": (4, "no comments"), "TOON": (4, "no comments"),
    "Protocol Buffer Text Format": (5, "can't be read without a schema"), "CSON": (5, "no description of the format"), "MiniYAML": (5, "one project"), "NEON": (5, "readers in PHP"), "Object Data Instance Notation": (5, "one trade, health records"), "STON": (5, "readers in Smalltalk"), "libconfig": (5, "readers in C"), "SDLang": (5, "few readers"), "MAML": (5, "new, few readers"),
}
READERS = {  # one well known reader for each language: PyPI, npm, Go proxy, crates.io. None: we know of no reader
    "TOML": ("tomlkit", "smol-toml", "github.com/!burnt!sushi/toml", "toml"), "YAML": ("PyYAML", "yaml", "go.yaml.in/yaml/v3", "serde_yaml_ng"), "XML Property List": ("plistlib (in Python)", "plist", "howett.net/plist", "plist"),
    "JSON5": ("json5", "json5", "github.com/titanous/json5", "json5"), "JSON with Comments": ("json5", "jsonc-parser", "github.com/tailscale/hujson", "jsonc-parser"), "KDL": ("ckdl", "@bgotink/kdl", "github.com/sblinch/kdl-go", "kdl"), "HCL": ("python-hcl2", "hcl2-parser", "github.com/hashicorp/hcl/v2", "hcl-rs"),
    "HOCON": ("pyhocon", "hocon-parser", "github.com/gurkankaymak/hocon", "hocon"), "edn": ("edn_format", "edn-data", "olympos.io/encoding/edn", "edn-rs"), "RON": (None, None, None, "ron"), "OpenStep Property List": ("openstep-plist", None, "howett.net/plist", None), "Hjson": ("hjson", "hjson", "github.com/hjson/hjson-go/v4", "deser-hjson"), "Amazon Ion": ("amazon.ion", "ion-js", "github.com/amazon-ion/ion-go", "ion-rs"),
}


def web(url): return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "configuration-format-study"}), timeout=30).read())
def newest(where, name):
    """The day of the newest release, or None."""
    if name is None: return None
    if " (in Python)" in name: return "with Python"
    try:
        if where == 0: return max(f["upload_time"] for r in web(f"https://pypi.org/pypi/{name}/json")["releases"].values() for f in r)[:10]
        if where == 1: d = web(f"https://registry.npmjs.org/{name.replace('/', '%2F')}"); return d["time"][d["dist-tags"]["latest"]][:10]
        if where == 2: return web(f"https://proxy.golang.org/{name}/@latest")["Time"][:10]
        return web(f"https://crates.io/api/v1/crates/{name}")["crate"]["updated_at"][:10]
    except Exception as e: return f"error: {e}"


def main(languages, out):
    known = yaml.safe_load(pathlib.Path(languages).read_text()); missing = [n for n in GENERAL + PROGRAMS + TEXTS if n not in known]; today = datetime.date(2026, 12, 23); rows = []
    with cf.ThreadPoolExecutor(8) as ex: days = {f: list(ex.map(newest, range(4), names)) for f, names in READERS.items()}
    for n in list(known) + [n for n in ADDED + missing if n not in known]:
        if n in TEXTS: rows.append([n, 2, "for texts"]); continue
        if n not in GENERAL + PROGRAMS + ADDED: rows.append([n, 1, known[n]["type"]]); continue
        if n in LEAVES: rows.append([n, *LEAVES[n]]); continue
        old = [l for l, d in zip(("Python", "JavaScript", "Go", "Rust"), days[n]) if not d or d.startswith("error") or d != "with Python" and (today - datetime.date.fromisoformat(d)).days > 3 * 365]
        rows.append([n, 5, "no reader with a release in the last three years in " + ", ".join(old)] if old else [n, None, "goes on"])
    left = collections.Counter(r[1] for r in rows); result = {"list": "github-linguist/linguist ebda35e, 9 December 2026", "formats": len(rows), "not known to GitHub": [n for n in ADDED + missing if n not in known], "leave at question": {str(k): v for k, v in sorted(left.items(), key=str) if k}, "go on": [r[0] for r in rows if r[1] is None], "from question 2 on": [r for r in rows if r[1] != 1], "newest releases": {f: dict(zip(("Python", "JavaScript", "Go", "Rust"), zip(READERS[f], d))) for f, d in days.items()}, "left at question 1": [r[0] for r in rows if r[1] == 1]}
    pathlib.Path(out).write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("left at question 1", "newest releases")}, ensure_ascii=False)); [print(f, d) for f, d in days.items()]


if __name__ == "__main__": main(*sys.argv[1:])
