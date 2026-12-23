"""A folder that everyone can write, read as one layer of the simplest harness.

    AGENTS.md                      says its text, always
    .agents/skills/NAME/SKILL.md   says its name and description always, and its text after the model has loaded it
    items.toml                     every other item, each under [[item]]. No agent reads this file today

The agent itself can't write items.toml, whatever anybody allows.
"""
import pathlib, re, tomllib


def read(folder):
    folder = pathlib.Path(folder); layer = [{"on": {"effect": "write", "target": "items.toml"}, "then": {"decide": "deny"}}]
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
