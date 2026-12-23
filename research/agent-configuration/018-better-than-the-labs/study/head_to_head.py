"""Part B: claude doctor, codex doctor and gal scan on the same 14 projects. No model is asked. Writes what each printed.

    python3 study/head_to_head.py GAL data/head-to-head.json"""
import concurrent.futures as cf, json, os, pathlib, re, subprocess, sys, tempfile
OK = "Run the tests with make test.\n"; SKILL = "---\nname: deploy\ndescription: how we deploy\n---\nSteps.\n"
GOOD = {"AGENTS.md": OK, "CLAUDE.md": "@AGENTS.md\n"}
HOOK = '{"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/check.sh"}]}]}}\n'
PROJECTS = {
    "none, two files joined": GOOD,
    "none, with a skill and a hook": {**GOOD, ".claude/skills/deploy/SKILL.md": SKILL, ".agents/skills/deploy/SKILL.md": SKILL, ".claude/settings.json": HOOK, ".claude/hooks/check.sh": "exit 0\n"},
    "Claude Code's settings have a syntax error": {**GOOD, ".claude/settings.json": '{"permissions": {"deny": ["Read(./.env)"]\n'},
    "Codex's settings have a syntax error": {**GOOD, ".codex/config.toml": 'sandbox_mode = "read-only\n'},
    "the tool servers' file has a syntax error": {**GOOD, ".mcp.json": '{"mcpServers": {"docs": {"command": "docs-server"}\n'},
    "a skill has no description": {**GOOD, ".claude/skills/deploy/SKILL.md": "---\nname: deploy\n---\nSteps.\n", ".agents/skills/deploy/SKILL.md": "---\nname: deploy\n---\nSteps.\n"},
    "an imported file is missing": {**GOOD, "CLAUDE.md": "@AGENTS.md\n@docs/style.md\n"},
    "a hook starts a program that is missing": {**GOOD, ".claude/settings.json": HOOK},
    "CLAUDE.md keeps AGENTS.md out": {"AGENTS.md": OK, "CLAUDE.md": "Use tabs.\n"},
    "a CLAUDE.md in the folder above keeps AGENTS.md out": {"AGENTS.md": OK, "../CLAUDE.md": "Use tabs.\n"},
    "an empty AGENTS.override.md hides AGENTS.md": {**GOOD, "AGENTS.override.md": ""},
    "AGENTS.md is too long for Codex": {**GOOD, "AGENTS.md": OK * 1500},
    "Codex never reads the only instructions": {"CLAUDE.md": OK},
    "a setting has a misspelled name": {**GOOD, ".claude/settings.json": '{"permision": {"deny": ["Read(./.env)"]}}\n', ".codex/config.toml": 'sandbx_mode = "read-only"\n'},
}

def main(gal, out):
    base = pathlib.Path(tempfile.mkdtemp(prefix="gal-018-")).resolve(); data = {}
    def one(job):
        i, (name, files) = job; root = base / str(i) / "shop"; home = base / str(i) / "home"; (home / ".codex").mkdir(parents=True); (root / ".git/objects").mkdir(parents=True); (root / ".git/refs").mkdir(); (root / ".git/HEAD").write_text("ref: refs/heads/main\n")
        # The person has trusted the project, so that Codex reads its settings.
        (home / ".codex/config.toml").write_text(f'[projects."{root}"]\ntrust_level = "trusted"\n')
        for path, text in files.items(): f = root / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text); f.suffix == ".sh" and f.chmod(0o755)
        env = {"PATH": os.environ["PATH"], "HOME": str(home), "CODEX_HOME": str(home / ".codex"), "TERM": "dumb", "NO_COLOR": "1", "DISABLE_TELEMETRY": "1", "DISABLE_AUTOUPDATER": "1"}
        said = {}
        for program, args in (("claude doctor", ["claude", "doctor"]), ("codex doctor", ["codex", "doctor"]), ("gal scan", [gal, "scan", "--all", "--for", "claude", "--for", "codex"])):
            try: r = subprocess.run(args, cwd=root, env=env, capture_output=True, text=True, timeout=50, stdin=subprocess.DEVNULL); text = r.stdout + r.stderr
            except subprocess.TimeoutExpired as e: text = "stopped after 50 seconds: " + ((e.stdout or b"").decode() if isinstance(e.stdout, bytes) else e.stdout or "")
            said[program] = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", text).replace(str(root), "PROJECT").replace(str(home), "HOME").replace(str(pathlib.Path.home()), "HOME")
        return name, said
    with cf.ThreadPoolExecutor(7) as ex: data = dict(ex.map(one, enumerate(PROJECTS.items())))
    version = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout.strip()
    pathlib.Path(out).write_text(json.dumps({"versions": [version("claude", "--version"), version("codex", "--version"), version(gal, "--version")], "said": data}, indent=1) + "\n")

if __name__ == "__main__": main(*sys.argv[1:])
