"""A folder that everyone can write, read into the four entries of the simplest harness.

    AGENTS.md                      guidance, always
    .agents/skills/NAME/SKILL.md   guidance on demand: its name and description always, its text when the model asks for it
    controls.toml                  controls: [[reach]], [[set]] and steps. No agent reads this file today
"""
import pathlib, re, tomllib


def read(folder):
    folder = pathlib.Path(folder); tell = []
    if (folder / "AGENTS.md").is_file(): tell.append({"text": (folder / "AGENTS.md").read_text(), "when": "always"})
    for f in sorted(folder.glob(".agents/skills/*/SKILL.md")):
        _, head, text = f.read_text().split("---\n", 2); about = re.search(r"(?m)^description: *(.+)$", head)[1]
        tell += [{"text": f"{f.parent.name}: {about}", "when": "always"}, {"text": text, "when": {"asked": f.parent.name}}]
    controls = folder / "controls.toml"
    return {"tell": tell, "reach": [{"effect": "*", "decision": "allow"}], "set": [], "steps": 20, **(tomllib.loads(controls.read_text()) if controls.is_file() else {})}
