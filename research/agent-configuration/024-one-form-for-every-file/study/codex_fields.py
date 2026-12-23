#!/usr/bin/env python3
"""Lists every documented file and field of Codex: python3 study/codex_fields.py DOCS data/codex/fields.json WITH-TEXT.json     DOCS holds the pages as Markdown, from https://learn.chatgpt.com/docs/. As in fields.py, the makers' words go to WITH-TEXT only."""
import collections, hashlib, json, pathlib, re, sys
from fields import words

PAGES = {"reference": "config_file_config_reference", "hooks": "hooks", "skills": "build_skills", "agents": "agent_configuration_subagents", "rules": "agent_configuration_rules", "managed": "enterprise_managed_configuration"}
KEY = re.compile(r"""\{\s*key: "([^"]+)",\s*type:\s*.*?,\s*description:\s*(?:"((?:[^"\\]|\\.)*)"|`([^`]*)`|'((?:[^'\\]|\\.)*)')""", re.S)
# The files that a person writes, and what the pages say about each.
FILES = {"AGENTS.md": "Instructions that Codex reads before doing any work", "AGENTS.override.md": "Instructions that Codex reads instead of the AGENTS.md in the same folder", ".agents/skills/<name>/SKILL.md": "A skill: a name, a description and steps that Codex reads when it uses the skill",
         ".agents/skills/<name>/agents/openai.yaml": "How a skill looks in the app, when it may start, and which tools it needs", ".codex/config.toml": "Settings of a project, loaded when you trust the project", "~/.codex/<profile>.config.toml": "A named set of settings, selected with --profile",
         "requirements.toml": "Settings enforced by an administrator that users can't override", "managed_config.toml": "Managed defaults that an administrator sets for the start of a session", "hooks.json": "Programs that run at events of the session", "rules/*.rules": "Which commands may run outside the sandbox",
         ".codex/agents/*.toml": "A custom agent: a name, a description, instructions and a model", ".codex-plugin/plugin.json": "The manifest of a plugin: what it bundles", ".agents/plugins/marketplace.json": "A list of plugins and where each comes from", "~/.codex/memories/": "What Codex remembers from earlier sessions"}


def main(docs, out, with_text):
    page = {k: (pathlib.Path(docs) / f"learn.chatgpt.com_docs_{n}.md").read_text() for k, n in PAGES.items()}; fields = []; add = lambda kind, name, text: fields.append({"kind": kind, "name": name, "text": words(text)})
    for name, text in FILES.items(): add("file", name, text)
    r = page["reference"]; cut = r.index("\n## `requirements.toml`")
    for kind, part in (("config.toml", r[:cut]), ("requirements.toml", r[cut:])):
        found = KEY.findall(part); assert len(found) == part.count('key: "'), (kind, len(found))
        # The page lists three keys twice. The first one counts.
        for name, *text in {f[0]: f for f in reversed(found)}.values(): add(kind, name, "".join(text))
    h = page["hooks"]; events = h[h.index("\n## Hooks\n"):h.index("\n## Schemas")]
    for m in re.finditer(r"^### (.+)$", events, re.M):
        for name in m[1].split(" and "): add("hook event", name, re.sub(r"(?m)^\|.*$", "", events[m.end():m.end() + 700]))
    s = page["skills"]; block = re.search(r"```yaml\n(interface:.*?)```", s, re.S)[1]; parent = ""
    for name, text in (("name", "The name of the skill. Codex shows it to the model"), ("description", "Explain when to use the skill and when to skip it. The CLI skill picker shows this text")): add("skill", name, text)
    for line in block.splitlines():
        m = re.match(r"( *)(?:- )?(\w+):(.*)", line)
        if m and not m[1] : parent = m[1 + 1]
        elif m and m[3].strip(): add("skill", f"{parent}.{m[2]}", re.sub(r'"', "", m[3]) if parent == "interface" else "When false, Codex won't implicitly invoke the skill based on user prompt" if parent == "policy" else "A tool that the skill needs: " + m[3].replace('"', ""))
    for m in re.finditer(r"^\| `(\w+)` +\| string \| +Yes +\| (.+?) *\|$", page["agents"], re.M): add("agent", m[1], m[2])
    for m in re.finditer(r"^- `(\w+)`(?: and `(\w+)`)? \*\*[^*]+\*\*: (.+)$", page["rules"], re.M): [add("command rule", n, m[3]) for n in m.groups()[:2] if n]
    head = {"read": "2026-12-23", "pages": {k: hashlib.sha256(v.encode()).hexdigest()[:16] for k, v in page.items()}}
    for path, rows in ((out, [{k: f[k] for k in ("kind", "name")} for f in fields]), (with_text, fields)): pathlib.Path(path).parent.mkdir(exist_ok=True); pathlib.Path(path).write_text(json.dumps({**head, "fields": rows}, indent=0, ensure_ascii=False) + "\n")
    print(len(fields), dict(collections.Counter(f["kind"] for f in fields))); print("no text:", [(f["kind"], f["name"]) for f in fields if not f["text"]]); print("twice:", [k for k, n in collections.Counter((f["kind"], f["name"]) for f in fields).items() if n > 1]); print([(f["kind"], f["name"], f["text"]) for f in fields if f["kind"] not in ("config.toml", "requirements.toml", "file")])


if __name__ == "__main__": main(*sys.argv[1:])
