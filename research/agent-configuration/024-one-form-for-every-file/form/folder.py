"""A folder in the one form, read as a layer, and written for the agents of today.

    AGENTS.md                      a text that is always said
    .agents/skills/NAME/SKILL.md   its description is always said, and its text just after the model has loaded it
    items.toml                     every other item, under [[guidance]] or [[control]]. Its last line is [end], so that a file that was cut is an error

Guidance is what the model gets before it answers: say, set and replace. Everything else is a control. Study 025 says why the file is written like this.

The first two are the open formats that people have already. `today` writes what Claude Code reads, and for Codex, which reads the first two as they are, the switch that lets it see what a skill is for. It returns what they can't be told in this way.
"""
import fnmatch, json, pathlib, re, tomllib
from form import place

END, WHEN = "[end]", ("after", "just", "events", "program")
OWN = {"on": {"target": "items.toml"}, "then": {"decide": "deny"}}  # an agent can't touch its own controls


def is_control(item): return "on" in item or not item["then"].keys() <= {"say", "set", "replace"}


def items(file):
    """The items of items.toml, or ValueError. Items of the same half keep their order."""
    lines = pathlib.Path(file).read_text().rstrip().split("\n")
    if lines.pop().strip() != END or END in map(str.strip, lines): raise ValueError(f"{file}: the last line has to be {END}. Was the file cut?")
    halves = tomllib.loads("\n".join(lines)); out = []
    if halves.keys() - {"guidance", "control"}: raise ValueError(f"{file} can only have [[guidance]] and [[control]]")
    for half, some in halves.items():
        for i in some if isinstance(some, list) else [None]:
            if not isinstance(i, dict): raise ValueError(f"{file}: {half} needs two brackets")
            when = {k: v for k, v in i.items() if k in WHEN}; item = {**({"when": when} if when else {}), **({"on": i["on"]} if "on" in i else {}), "then": {k: v for k, v in i.items() if k not in WHEN and k != "on"}}
            if is_control(item) != (half == "control"): raise ValueError(f"{file}: this isn't {half}: {i}")
            if half == "control" and not ("on" in i or when): raise ValueError(f"{file}: a control needs on, or after, just, events or program: {i}")
            out.append(item)
    return out


def fits_nothing(items, who, effects, places, programs):
    """What the items name and nobody has: somebody who can't act here, an action that the agent can't do, a place that doesn't exist, a program that isn't there. A file can be right and guard the wrong place, and only the project shows it. Study 027. It is a warning, because the place may come later."""
    for i in items:
        for p in [i.get("on", {})] + [i.get("when", {}).get(k, {}) for k in ("after", "just")]:
            if "by" in p and p["by"] not in who or "effect" in p and p["effect"] not in effects or "target" in p and not any(fnmatch.fnmatchcase(place(x), place(p["target"])) for x in places): yield p
        if i["then"].get("perform", None) not in (None, *programs): yield i["then"]


def read(folder):
    folder = pathlib.Path(folder); layer = [OWN]
    if (folder / "AGENTS.md").is_file(): layer.append({"then": {"say": (folder / "AGENTS.md").read_text()}})
    for f in sorted(folder.glob(".agents/skills/*/SKILL.md")):
        parts = re.fullmatch(r"---\n(.*?\n)---\n(.*)", f.read_text(), re.S); about = parts and re.search(r"(?m)^description: *(.+)$", parts[1]); name = f.parent.name
        if not about: raise ValueError(f"{f} has no description")
        layer += [{"then": {"say": f"{name}: {about[1]}"}}, {"when": {"after": {"effect": "load", "target": name}}, "then": {"say": parts[2]}}]
    return layer + (items(folder / "items.toml") if (folder / "items.toml").is_file() else [])


def today(folder):
    """Writes CLAUDE.md, .claude/skills, .claude/settings.json and .codex/config.toml from the folder. An existing file stays as it is and is an error."""
    folder = pathlib.Path(folder); rules, left = {"deny": ["Read(./items.toml)", "Edit(./items.toml)", "Edit(./.claude/**)", "Edit(./.codex/**)"], "ask": []}, {"Claude Code": [], "Codex": [OWN]}; new = {}
    for i in (items(folder / "items.toml") if (folder / "items.toml").is_file() else []):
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
