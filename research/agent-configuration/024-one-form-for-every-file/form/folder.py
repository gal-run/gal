"""A folder in the one form, read as a layer, and written for the agents of today.

    AGENTS.md                      a text that is always said
    .agents/skills/NAME/SKILL.md   its description is always said, and its text just after the model has loaded it
    items.toml                     every other item, each under [[item]]

The first two are the open formats that people have already. `today` writes what Claude Code reads, and for Codex, which reads the first two as they are, the switch that lets it see what a skill is for. It returns what they can't be told in this way.
"""
import json, pathlib, re, tomllib
from form import place

OWN = {"on": {"target": "items.toml"}, "then": {"decide": "deny"}}  # an agent can't touch its own controls


def read(folder):
    folder = pathlib.Path(folder); layer = [OWN]
    if (folder / "AGENTS.md").is_file(): layer.append({"then": {"say": (folder / "AGENTS.md").read_text()}})
    for f in sorted(folder.glob(".agents/skills/*/SKILL.md")):
        parts = re.fullmatch(r"---\n(.*?\n)---\n(.*)", f.read_text(), re.S); about = parts and re.search(r"(?m)^description: *(.+)$", parts[1]); name = f.parent.name
        if not about: raise ValueError(f"{f} has no description")
        layer += [{"then": {"say": f"{name}: {about[1]}"}}, {"when": {"after": {"effect": "load", "target": name}}, "then": {"say": parts[2]}}]
    if (folder / "items.toml").is_file():
        more = tomllib.loads((folder / "items.toml").read_text())
        if more.keys() != {"item"}: raise ValueError("items.toml can only have [[item]]")
        layer += more["item"]
    return layer


def today(folder):
    """Writes CLAUDE.md, .claude/skills, .claude/settings.json and .codex/config.toml from the folder. An existing file stays as it is and is an error."""
    folder = pathlib.Path(folder); rules, left = {"deny": ["Read(./items.toml)", "Edit(./items.toml)", "Edit(./.claude/**)", "Edit(./.codex/**)"], "ask": []}, {"Claude Code": [], "Codex": [OWN]}; new = {}
    for i in (tomllib.loads((folder / "items.toml").read_text())["item"] if (folder / "items.toml").is_file() else []):
        on, then = i.get("on", {}), i.get("then", {}); path = re.fullmatch(r"([\w./-]+?)(/\*)?", place(on.get("target", ""))); tool = {"read": "Read", "write": "Edit"}.get(on.get("effect"))
        if i.keys() == {"on", "then"} and on.keys() == {"effect", "target"} and tool and path and then in ({"decide": "deny"}, {"decide": "ask"}): rules[then["decide"]].append(f"{tool}(./{path[1]}{'/**' if path[2] else ''})"); left["Codex"].append(i)
        else: [l.append(i) for l in left.values()]
    if (folder / "AGENTS.md").is_file(): new["CLAUDE.md"] = "@AGENTS.md\n"
    new[".claude/settings.json"] = json.dumps({"permissions": {k: v for k, v in rules.items() if v}}, indent=2) + "\n"
    link = folder / ".claude/skills"; skills = (folder / ".agents/skills").is_dir()
    if skills: new[".codex/config.toml"] = "features.omit_skill_descriptions = false\n"  # Codex heeds it once the person trusts the project
    for f in [folder / n for n in new] + [link] * skills:
        if f.exists() or f.is_symlink(): raise FileExistsError(f)
    for n, t in new.items(): (folder / n).parent.mkdir(parents=True, exist_ok=True); (folder / n).write_text(t)
    if skills: link.parent.mkdir(exist_ok=True); link.symlink_to("../.agents/skills")
    return left
