"""What one project's agent files say, from file names and texts alone. No network. See ../prereg.md, section 1."""
import json, re

SYMLINK = 0o120000
FAMILIES = ("shared", "claude", "cursor", "copilot", "gemini", "other")

# Which of the 27 agents of study 005 start with this file in a project, by their documentation of 14 December 2026
# (study 004, data/portable-20261214.json, plus each agent's own file). An agent that reads a file only after a
# setting names it (Gemini CLI for AGENTS.md, Goose for CLAUDE.md) is not in the list.
ALL = 27
READS_CLAUDE = {"claude-code", "github-copilot", "vs-code", "devin-desktop", "amp", "zed", "opencode", "factory", "muse-code", "pi",
                "hermes-agent", "kilo-code", "oh-my-pi", "openhands"}
READS_AGENTS = {"claude-code", "openai-codex", "github-copilot", "vs-code", "kiro", "devin-desktop", "cline", "amp", "zed", "goose", "opencode",
                "factory", "antigravity-cli", "grok-build", "muse-code", "deepseek-harness", "mistral-vibe", "pi", "zcode", "kimi-code-cli",
                "qwen-code", "hermes-agent", "kilo-code", "oh-my-pi", "openhands"}
READS = {
    "AGENTS.md": READS_AGENTS,
    "CLAUDE.md": READS_CLAUDE,
    # Study 004 names this project path for Muse Code (first matching path at
    # this level) and Oh My Pi. A home-directory path is a different location.
    ".claude/CLAUDE.md": {"muse-code", "oh-my-pi"},
    "GEMINI.md": {"gemini-cli", "antigravity-cli", "github-copilot", "zed", "openhands"},
    ".github/copilot-instructions.md": {"github-copilot", "vs-code", "zed"},
    ".cursor/rules": {"grok-build", "devin-desktop", "hermes-agent"},
    ".cursorrules": {"grok-build", "devin-desktop", "cline", "zed", "hermes-agent", "openhands"},
    ".windsurfrules": {"devin-desktop", "cline", "zed"},
    ".clinerules": {"cline", "zed"},
}
OTHER = {".windsurfrules", ".windsurf", ".clinerules", ".kiro", ".rules", ".goosehints", ".junie", ".roo", ".codex", ".opencode", "opencode.json",
         "QWEN.md", ".factory", ".amp", ".devin"}
SHARED = {"AGENTS.md", ".agents"}   # .agents was first counted as an agent of its own; corrected after the first sample, before the second


def families(p):
    """File categories define the sample. A category can have many readers or none."""
    root, found = p["root"], set()
    if SHARED & set(root):
        found.add("shared")
    if "CLAUDE.md" in root or p["claude"]:
        found.add("claude")
    if ".cursorrules" in root or p["cursor"]:
        found.add("cursor")
    # The sample lists .github but never opens its instructions directory.
    # A folder name alone tells us nothing about the files inside.
    if "copilot-instructions.md" in p["github"]:
        found.add("copilot")
    if "GEMINI.md" in root or ".gemini" in root:
        found.add("gemini")
    if OTHER & set(root):
        found.add("other")
    return found


def instruction_files(p):
    here = [n for n in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", ".windsurfrules", ".clinerules") if n in p["root"]]
    if "CLAUDE.md" in p["claude"]:
        here.append(".claude/CLAUDE.md")
    if "copilot-instructions.md" in p["github"]:
        here.append(".github/copilot-instructions.md")
    if p["cursor"]:
        here.append(".cursor/rules")
    return here


def left_out(p):
    """H1 and H3 use the same union of readers. Only out-of-scope projects have no result."""
    here = instruction_files(p)
    if not here and not families(p):
        return None
    # An agent project with settings or skills alone reaches zero agents in this table.
    return ALL - len(set().union(*(READS[f] for f in here)))


def plain(text):
    return re.sub(r"\s+", " ", text or "").strip()


def claude_file(p):
    """An empty root file still takes precedence over the nested copy."""
    claude = p["texts"].get("CLAUDE.md")
    if claude is None:
        return p["texts"].get(".claude/CLAUDE.md"), p["claude"]
    return claude, p["root"]


def pair(p):
    """How AGENTS.md and CLAUDE.md relate: link, same, names (one imports or names the other) or two. None if not both."""
    agents = p["texts"].get("AGENTS.md")
    claude, folder = claude_file(p)
    if agents is None or claude is None:
        return None
    if SYMLINK in (p["root"].get("AGENTS.md"), folder.get("CLAUDE.md")):
        return "link"
    if plain(agents) == plain(claude):
        return "same"
    if re.search(r"agents\.md", claude, re.I) or re.search(r"claude\.md", agents, re.I):
        return "names"
    return "two"


def settings(p):
    """The committed .claude/settings.json and its permissions; empty if absent or not readable as such."""
    try:
        s = json.loads(p["texts"].get(".claude/settings.json") or "{}")
    except ValueError:
        s = {}
    s = s if isinstance(s, dict) else {}
    return s, s["permissions"] if isinstance(s.get("permissions"), dict) else {}


def deny(p):
    """For a committed .claude/settings.json that denies reading a file: is the sandbox on in the same file?"""
    s, permissions = settings(p)
    deny_list = permissions.get("deny")
    if not isinstance(deny_list, list):
        return None
    rules = [r for r in deny_list if isinstance(r, str) and r.startswith("Read(")]
    if not rules:
        return None
    box = s.get("sandbox")
    return "sandbox" if isinstance(box, dict) and box.get("enabled") is True else "no sandbox"


def classify(p):
    return {"families": sorted(families(p)), "files": instruction_files(p), "left_out": left_out(p),
            "uninspected_instructions": "instructions" in p["github"], "pair": pair(p), "deny": deny(p)}
