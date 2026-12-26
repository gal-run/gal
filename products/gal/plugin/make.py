"""Makes the plugin for Claude Code, Codex and Gemini CLI. usage: python3 -I make.py FOLDER

No agent loads a file of this folder here. What the script writes is a small repository of its own, and changes go here, not there."""
import json
import pathlib
import re
import sys

NAME, SKILL, REPOSITORY = "gal", "agent-instructions-and-rules", "https://github.com/gal-run/plugin"
WHAT = 'Shows which of your instructions, skills and settings arrive at which coding agent, and turns a line such as "never read .env" into a rule that holds.'
WHO = {"name": "GAL Runtime", "url": "https://gal.run"}

here = pathlib.Path(__file__).resolve().parent
if len(sys.argv) != 2:
    sys.exit("usage: python3 -I make.py FOLDER")
out = pathlib.Path(sys.argv[1])
if out.exists() and any(out.iterdir()):
    sys.exit(f"{out} isn't empty")
version = re.search(r'(?m)^version = "(.+)"$', (here / "../cli/Cargo.toml").read_text(encoding="utf-8")).group(1)
about = {"name": NAME, "version": version, "description": WHAT}
# Claude Code reads the first two, Codex the first and the third, and Gemini CLI the last one.
written = {
    ".claude-plugin/marketplace.json": {"name": "gal-run", "owner": WHO, "description": WHAT, "plugins": [{"name": NAME, "source": "./", "description": WHAT}]},
    ".claude-plugin/plugin.json": {**about, "displayName": "GAL", "author": WHO, "homepage": "https://gal.run/docs", "repository": REPOSITORY, "license": "Apache-2.0",
                                   "keywords": ["agents-md", "claude-md", "codex", "gemini-cli", "opencode", "rules", "skills"],
                                   # What the directory of Claude shows beside the plugin.
                                   "icon": ".claude-plugin/icon.png", "privacyPolicyUrl": f"{REPOSITORY}/blob/main/PRIVACY.md"},
    "plugin.json": {"$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", **about},
    "gemini-extension.json": about,
}
copied = {
    f"skills/{SKILL}/SKILL.md": here / "the-skill.md",
    "README.md": here / "README.md",
    "PRIVACY.md": here / "privacy.md",
    "LICENSE": here / "../../../LICENSE",
    ".claude-plugin/icon.png": here / "icon.png",
}
files = {name: (json.dumps(words, indent=2, ensure_ascii=False) + "\n").encode() for name, words in written.items()}
files |= {name: source.read_bytes() for name, source in copied.items()}
for name, data in files.items():
    (out / name).parent.mkdir(parents=True, exist_ok=True)
    (out / name).write_bytes(data)
print(f"{NAME} {version}: {len(files)} files in {out}")
