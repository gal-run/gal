"""The other formats, on equal terms with the three of files.py: how each is usually written, and one reader in Python for each. Needs PyYAML, ckdl, json5, pyhocon, python-hcl2 and amazon.ion."""
import json, re, xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, quoteattr
import amazon.ion.simpleion as ion, ckdl, hcl2, json5, pyhocon
import files
from files import READ, WRITE, quoted
from form import WHEN

PARTS = ("when", "on", "then")
def layout(items, key): return re.sub(r'(?m)^( *)"(\w+)":', key, json.dumps({"item": items}, indent=2, ensure_ascii=False)) + "\n"
def long(text): return isinstance(text, str) and text.count("\n") > 1


# the two halves by name: TOML with an end, and [[guidance]] or [[control]] instead of [[item]]
def by_place(i): return "on" in i
def by_reader(i): return "on" in i or not i.get("then", {}).keys() <= {"say", "set", "replace"}
def to_halves(items, control):
    line = lambda i: [f"{k} = {quoted(v)}" for k, v in i.get("when", {}).items()] + ([f"on = {quoted(i['on'])}"] if "on" in i else []) + [f"{k} = {quoted(v)}" for k, v in i["then"].items()]
    return "\n".join("\n".join(["[[control]]" if control(i) else "[[guidance]]"] + line(i)) + "\n" for i in items) + "\n" + files.MARK + "\n"
def halves(text, control):
    found = files.marked(text); out = []
    if found.keys() - {"guidance", "control"} or not all(isinstance(x, list) and all(isinstance(i, dict) for i in x) for x in found.values()): raise ValueError("only [[guidance]] and [[control]]")
    for half, some in found.items():
        for i in some:
            when = {k: v for k, v in i.items() if k in WHEN}; out.append({**({"when": when} if when else {}), **({"on": i["on"]} if "on" in i else {}), "then": {k: v for k, v in i.items() if k not in WHEN and k != "on"}})
            if control(out[-1]) != (half == "control") or half == "control" and not ("on" in i or when): raise ValueError(f"this isn't {half}")
    return {"item": sorted(out, key=control)}


# JSON with comments: a comment is a space
def commented(text): return json.loads(re.sub(r'("(?:[^"\\]|\\.)*")|//[^\n]*|/\*.*?\*/', lambda m: m[1] or " ", text, flags=re.S))


# KDL
def to_kdl(items):
    text = lambda v: '#"""\n' + v + '\n"""#' if long(v) else json.dumps(v, ensure_ascii=False)
    props = lambda d: "".join(f" {k}={text(v)}" for k, v in d.items())
    def node(name, d):
        flat = all(not isinstance(v, (dict, list)) for v in d.values())
        return f"    {name}{props(d)}\n" if flat else f"    {name} {{\n" + "".join(f"        {k}" + (props(v) if isinstance(v, dict) else "".join(" " + text(x) for x in v)) + "\n" for k, v in d.items()) + "    }\n"
    return "\n".join("item {\n" + "".join(node(p, i[p]) for p in PARTS if p in i) + "}\n" for i in items)
def from_kdl(text):
    def whole(v): return int(v) if isinstance(v, float) and v.is_integer() else v
    def part(n):
        if n.args and n.properties or n.args and n.children: raise ValueError("values and names in one node")
        if n.args: return [whole(a) for a in n.args]
        out = {k: whole(v) for k, v in n.properties.items()}
        for c in n.children:
            if c.name in out: raise ValueError("a name twice")
            out[c.name] = part(c)
        return out
    doc = ckdl.parse(text); out = []
    for n in doc.nodes:
        if n.name != "item" or n.args: raise ValueError("only item")
        out.append(part(n))
    return {"item": out}


# XML
def to_xml(items):
    def pattern(name, d): return f"<{name}" + "".join(f" {k}={quoteattr(str(v))}" for k, v in d.items()) + "/>"
    def inside(k, v):
        if k in ("after", "just", "set"): return pattern(k, v)
        return f"<{k}><find>{escape(v[0])}</find><with>{escape(v[1])}</with></{k}>" if k == "replace" else f"<{k}>{escape(str(v))}</{k}>"
    out = []
    for i in items:
        lines = [f"    <{p}>{''.join(inside(k, v) for k, v in i[p].items())}</{p}>" for p in ("when",) if p in i] + (["    " + pattern("on", i["on"])] if "on" in i else []) + [f"    <then>{''.join(inside(k, v) for k, v in i['then'].items())}</then>"]
        out.append("  <item>\n" + "\n".join(lines) + "\n  </item>\n")
    return "<items>\n" + "".join(out) + "</items>\n"
def from_xml(text):
    root = ET.fromstring(text)
    def bare(e):
        if (e.text or "").strip() or any((c.tail or "").strip() for c in e): raise ValueError("a text where none belongs")
    def leaf(e):
        if e.tag in ("after", "just", "set", "on"):
            bare(e)
            if len(e): raise ValueError("a part where none belongs")
            return dict(e.attrib)
        if e.attrib: return {**e.attrib}
        if e.tag == "replace": bare(e); return [c.text or "" for c in e] if [c.tag for c in e] == ["find", "with"] else {c.tag: "" for c in e}
        if len(e): raise ValueError("a part where none belongs")
        return int(e.text) if e.tag == "events" else e.text or ""
    def group(e, deep):
        bare(e); out = dict(e.attrib)
        for c in e:
            if c.tag in out: raise ValueError("a name twice")
            out[c.tag] = group(c, deep - 1) if deep and c.tag in ("when", "then") else leaf(c)
        return out
    if root.tag != "items" or root.attrib or any(i.tag != "item" for i in root): raise ValueError("only item")
    bare(root); return {"item": [group(i, 1) for i in root]}


# HCL
def to_hcl(items):
    def value(v): return "<<EOT\n" + v + "EOT" if long(v) else "{ " + ", ".join(f"{k} = {value(x)}" for k, x in v.items()) + " }" if isinstance(v, dict) and v else "{}" if v == {} else "[" + ", ".join(map(value, v)) + "]" if isinstance(v, list) else json.dumps(v, ensure_ascii=False)
    return "\n".join("item {\n" + "".join(f"  {p} {{\n" + "".join(f"    {k} = {value(v)}\n" for k, v in i[p].items()) + "  }\n" for p in PARTS if p in i) + "}\n" for i in items)
def from_hcl(text):
    def clean(v):
        if isinstance(v, list): return [clean(x) for x in v]
        if isinstance(v, dict): return {clean(k) if k[:1] == '"' else k: clean(x) for k, x in v.items() if not k.startswith("__")}
        if isinstance(v, str) and v[:1] == '"':
            if v.startswith('"<<'): m = re.fullmatch(r'"<<-?(\w+)\n(.*?)\s*\1"?', v, re.S); return m[2] + "\n" if m else v
            try: return json.loads(v, strict=False)
            except ValueError: raise ValueError("a text that can't be read")
        if isinstance(v, str): raise ValueError("a name without a value")
        return v
    def one(b, name):
        if name in b:
            if not isinstance(b[name], list) or len(b[name]) != 1: raise ValueError("a part twice")
            b[name] = b[name][0]
    found = clean(hcl2.loads(text))
    for i in found.get("item", []):
        for p in PARTS: one(i, p)
    return found


# HOCON
def to_hocon(items):
    def value(v, deep=0):
        if long(v): return '"""' + v + '"""'
        if isinstance(v, dict) and v: return "{ " + ", ".join(f"{json.dumps(k) if not k.isidentifier() else k} = {value(x)}" for k, x in v.items()) + " }"
        return "{}" if v == {} else "[" + ", ".join(map(value, v)) + "]" if isinstance(v, list) else json.dumps(v, ensure_ascii=False)
    return "item = [\n" + "".join("  {\n" + "".join(f"    {p}.{k} = {value(v)}\n" for p in ("when", "then") for k, v in i.get(p, {}).items()) + (f"    on = {value(i['on'])}\n" if "on" in i else "") + "  }\n" for i in items) + "]\n"
def plain(v): return {k.strip('"'): plain(x) for k, x in v.items()} if isinstance(v, dict) else [plain(x) for x in v] if isinstance(v, list) else v


def ended(read, mark):
    """The same reader, for a file whose last line, and no other, is the mark."""
    def reader(text):
        lines = text.rstrip().split("\n")
        if lines.pop() != mark or mark in lines: raise ValueError("the end of the file is missing")
        return read("\n".join(lines) + "\n")
    return reader


def add(name, write, read, mark=None):
    WRITE[name] = write; READ[name] = read
    if mark: WRITE[name + " with an end"] = lambda items: write(items) + mark + "\n"; READ[name + " with an end"] = ended(read, mark)


add("Guidance and controls", lambda items: to_halves(items, by_place), lambda text: halves(text, by_place))
add("Guidance and controls, by reader", lambda items: to_halves(items, by_reader), lambda text: halves(text, by_reader))
add("YAML", WRITE["YAML"], READ["YAML"], "...")
add("JSON with Comments", WRITE["JSON"], commented)
add("JSON5", lambda items: json5.dumps({"item": items}, indent=2, quote_keys=False, trailing_commas=True, ensure_ascii=False) + "\n", json5.loads)
add("Amazon Ion", lambda items: layout(items, r"\1\2:"), lambda text: json.loads(json.dumps(ion.loads(text), default=lambda x: dict(x) if hasattr(x, "items") else str(x))))
add("KDL", to_kdl, from_kdl, "// end")
add("XML", to_xml, from_xml)
add("HCL", to_hcl, from_hcl, "# end")
add("HOCON", to_hocon, lambda text: plain(pyhocon.ConfigFactory.parse_string(text).as_plain_ordered_dict()))
