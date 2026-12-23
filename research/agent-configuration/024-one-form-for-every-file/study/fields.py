#!/usr/bin/env python3
"""Lists every documented file type and field of Claude Code: python3 study/fields.py DOCS data/fields.json WITH-TEXT.json

DOCS is a folder with the pages as Markdown, from https://code.claude.com/docs/en/NAME.md. WITH-TEXT also holds the first words of each description, for the second coder. The text belongs to its maker, so it isn't in this repository."""
import hashlib, json, pathlib, re, sys

PAGES = ("claude-directory", "settings-reference", "skills", "sub-agents", "output-styles", "memory", "hooks", "mcp", "plugins-reference")


def words(t, n=24):
    """The first words of a description, without links and marks."""
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t); t = re.sub(r"^\W*(\*\*[^*]+\*\*:?)?\s*", "", re.sub(r"\s+", " ", t)); return " ".join(t.split()[:n])


def main(docs, out, with_text):
    page = {p: (pathlib.Path(docs) / f"{p}.md").read_text() for p in PAGES}; fields = []; add = lambda kind, name, text: fields.append({"kind": kind, "name": name, "text": words(text)})
    rows = lambda text: [[c.strip() for c in l.strip().strip("|").split(" | ")] for l in text.splitlines() if l.startswith("| ")]
    part = lambda text, start, stop: text[text.index(start):text.index(stop, text.index(start) + 9)]
    d = page["claude-directory"]
    for r in rows(d[d.index("| File | Scope | Commit"):d.index("| File | Frontmatter fields")]):
        if "`" in r[0]: add("file", re.search(r"`([^`]+)`", r[0])[1], r[3])
    for r in rows(d[d.index("| File | Location | Purpose"):])[:6]:
        if r[0].startswith("`"): add("file", r[0].strip("`"), r[2])
    s = page["settings-reference"]
    for m in re.finditer(r"^### `([^`]+)`$", s, re.M): add("settings.json", m[1], s[m.end():m.end() + 900])
    table = {m[1]: re.findall(r"`([\w-]+)`", m[2]) for m in re.finditer(r"^\| `(agents|output-styles|skills|rules)/[^|]*\| ((?:`[\w-]+`(?:, )?)+)", d, re.M)}
    for kind, source in (("skills", "skills"), ("agents", "sub-agents"), ("output-styles", "output-styles"), ("rules", "memory")):
        text = {re.sub(r"\W+$", "", r[0].strip("`")): r[-1] for r in rows(page[source]) if r[0].startswith("`")}
        for name in table[kind]: add(kind, name, text.get(name, ""))
    h = page["hooks"]; events = h[h.index("\n## Hook events"):]
    for m in re.finditer(r"^### (?!Limitations|Disclaimer)([A-Z]\w+)$", events, re.M): add("hook event", m[1], events[m.end():m.end() + 700])
    for name in ("type", "command", "args", "env", "url", "headers", "headersHelper", "oauth", "alwaysLoad"):
        m = re.search(rf'"{name}": ', page["mcp"]); assert m, name; about = re.search(rf"[^.\n]*`{name}`[^.\n]*\.", page["mcp"]); add("mcp server", name, about[0] if about else "")
    p = page["plugins-reference"]; heads = [(m.start(), m[1]) for m in re.finditer(r"^#{2,4} (.+)$", p, re.M)]
    for m in re.finditer(r"^\| `([\w$.]+)`(?: / `(\w+)`)? \| (.+)\|$", p, re.M):
        head = [t for at, t in heads if at < m.start()][-1].lower(); cells = m[3].split(" | ")
        kind = "language server" if "lsp" in head or "language" in head else "monitor" if "monitor" in head else "plugin" if "field" in head or "metadata" in head or "component" in head and "path" in head else None
        if kind: [add(kind, n, cells[-1]) for n in m.groups()[:2] if n]
    head = {"read": "2026-12-23", "pages": {k: hashlib.sha256(v.encode()).hexdigest()[:16] for k, v in page.items()}}
    for path, rows_ in ((out, [{k: f[k] for k in ("kind", "name")} for f in fields]), (with_text, fields)): pathlib.Path(path).write_text(json.dumps({**head, "fields": rows_}, indent=0, ensure_ascii=False) + "\n")
    import collections; print(len(fields), collections.Counter(f["kind"] for f in fields)); print([h for _, h in heads if re.search("field|metadata|component|lsp|monitor|user", h, re.I)])
    print("no text:", [(f["kind"], f["name"]) for f in fields if not f["text"]]); print("twice:", [k for k, n in collections.Counter((f["kind"], f["name"]) for f in fields).items() if n > 1])


if __name__ == "__main__": main(*sys.argv[1:])
