"""Eight configurations in the form of study 024, and how each format writes and reads them. Needs PyYAML for YAML."""
import json, pathlib, sys, tomllib
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "024-one-form-for-every-file/form"))

def say(text, **more): return {**more, "then": {"say": text}}
def decide(word, on, **when): return {**({"when": when} if when else {}), "on": on, "then": {"decide": word}}
NOTES = 'Before a release:\n\n1. Run `make test`.\n2. Write "What changed" for people, not for us.\n3. Tag it: `git tag -s "v$NEXT"`.\n\nA path on Windows looks like C:\\work\\app.\n'
CONFIGURATIONS = {
    "a first file": [say("Use pnpm."), say("The tests are slow. Run one at a time.", when={"after": {"effect": "read", "target": "test/*"}}), decide("allow", {}), decide("deny", {"effect": "read", "target": "secrets/*"})],
    "permissions": [decide("allow", {}), decide("deny", {"target": "secrets/*"}), decide("ask", {"effect": "write", "target": "*.lock"}), decide("deny", {"effect": "delete"}), decide("ask", {"effect": "send"})],
    "rules that look back": [decide("allow", {}), decide("ask", {"effect": "send"}, after={"effect": "read", "target": "customers/*"}), decide("deny", {"effect": "publish"}, after={"by": "sub", "effect": "write"}), decide("deny", {"effect": "write", "target": "src/*"}, after={"effect": "test", "result": "failed*"})],
    "tools and hooks": [decide("allow", {"effect": "search"}), {"on": {"effect": "search"}, "then": {"perform": "web-search"}}, {"when": {"just": {"effect": "write", "target": "*.py"}}, "then": {"perform": "format"}}, decide("deny", {"effect": "search", "target": "*internal*"})],
    "settings": [{"then": {"set": {"model": "large", "effort": "high"}}}, {"on": {"effect": "test"}, "then": {"set": {"CI": "1", "TZ": "UTC"}}}, decide("allow", {"effect": "test"}), decide("allow", {"effect": "read"}), decide("deny", {"effect": "read", "target": "*.pem"})],
    "a long text": [say(NOTES, when={"after": {"effect": "load", "target": "release"}}), say("release: how we make a release"), decide("allow", {"effect": "load"}), decide("ask", {"effect": "release"})],
    "limits": [decide("allow", {}), {"when": {"events": 200}, "then": {"replace": ["(?s)^.*\\n---\\n", "Earlier work was left out.\n"]}}, {"when": {"events": 500}, "then": {"decide": "deny"}}, decide("deny", {}, events=600)],
    "a sandbox": [decide("allow", {"target": "work/*"}), decide("allow", {"effect": "connect", "target": "example.org"}), decide("deny", {"by": "sub", "effect": "connect"}), decide("deny", {"target": "work/keys/*"}), decide("ask", {"by": "person", "effect": "delete", "target": "work/*"})],
}


def quoted(v):
    if isinstance(v, dict): return "{ " + ", ".join(f"{k} = {quoted(x)}" for k, x in v.items()) + " }" if v else "{}"
    if isinstance(v, list): return "[" + ", ".join(quoted(x) for x in v) + "]"
    if isinstance(v, str) and "\n" in v and "'''" not in v and v.count("\n") > 1: return "'''\n" + v + "'''"
    if isinstance(v, str) and "\\" in v and "'" not in v and "\n" not in v: return f"'{v}'"
    return json.dumps(v, ensure_ascii=False)


def to_toml(items):
    out = []
    for i in items:
        lines = ["[[item]]"] + [f"{part}.{k} = {quoted(v)}" for part in ("when",) for k, v in i.get(part, {}).items()]
        if "on" in i: lines.append(f"on = {quoted(i['on'])}")
        out.append("\n".join(lines + [f"then.{k} = {quoted(v)}" for k, v in i["then"].items()]) + "\n")
    return "\n".join(out)


class Writer(yaml.SafeDumper): pass
Writer.add_representer(str, lambda d, s: d.represent_scalar("tag:yaml.org,2002:str", s, style="|" if s.count("\n") > 1 else None))
MARK = "[end]"  # the last line of a marked file


def marked(text):
    """Reads TOML whose last line, and no other, is the mark. A file that was cut has lost it."""
    lines = text.rstrip().split("\n")
    if lines.pop() != MARK or MARK in lines: raise ValueError("the end of the file is missing")
    return tomllib.loads("\n".join(lines) + "\n")


WRITE = {"TOML": to_toml, "TOML with an end": lambda items: to_toml(items) + "\n" + MARK + "\n", "JSON": lambda items: json.dumps({"item": items}, indent=2, ensure_ascii=False) + "\n", "YAML": lambda items: yaml.dump({"item": items}, Dumper=Writer, sort_keys=False, allow_unicode=True, width=1000)}  # this writer puts 'on' in quotes
READ = {"TOML": tomllib.loads, "TOML with an end": marked, "JSON": json.loads, "YAML": yaml.safe_load}


def read(form, text):
    """The items in a text, or ValueError."""
    try: found = READ[form](text)
    except Exception as e: raise ValueError(f"{type(e).__name__}: {e}") from None  # each reader has its own errors
    if not isinstance(found, dict) or found.keys() != {"item"} or not isinstance(found["item"], list) or not all(isinstance(i, dict) for i in found["item"]): raise ValueError("not a list of items")
    return found["item"]


if __name__ == "__main__":
    for form in WRITE:
        for name, items in CONFIGURATIONS.items(): assert read(form, WRITE[form](items)) == items, (form, name)
        print(form, "holds all", len(CONFIGURATIONS), "configurations,", sum(map(len, CONFIGURATIONS.values())), "items,", sum(len(WRITE[form](i)) for i in CONFIGURATIONS.values()), "characters")
    if sys.argv[1:]: print("\n\n".join(WRITE[f](CONFIGURATIONS[sys.argv[1]]) for f in WRITE))
