"""Exploratory, written after the first sample was seen: what a project carries for its agents besides instruction files.

python3 parts.py RAW_DIR writes RAW_DIR/parts.json with counts only."""
import collections, json, pathlib, sys
import classify as c
from count import load_sample, save_counts


def parts(p):
    (s, permissions), out = c.settings(p), set()
    if "skills" in p["claude"]:
        out.add("skills in .claude")
    if ".agents" in p["root"]:
        out.add(".agents folder")
    if {"commands", "agents"} & set(p["claude"]):
        out.add("commands or agents in .claude")
    if "rules" in p["claude"]:
        out.add("rules in .claude")
    if s.get("hooks"):
        out.add("hooks")
    if permissions.get("deny"):
        out.add("a deny of any kind")
    if ".mcp.json" in p["root"]:
        out.add("tool servers in .mcp.json")
    return out


# Parts that most of the 26 other agents don't document that they read or import (study 004): hooks (9 do), commands and subagents (8 do), and
# Claude Code's permission rules. Skills (25), tool servers (21) and CLAUDE.md with .claude/rules (19) are read or imported by most.
STAY_BEHIND = {"commands or agents in .claude", "hooks", "a deny of any kind"}


def linked_claude_length(p):
    """Measure normalized CLAUDE.md text when either file names the other."""
    if c.pair(p) != "names":
        return None
    text, _ = c.claude_file(p)
    return "claude_under_200" if len(c.plain(text)) < 200 else "claude_200_or_more"


def tally(projects):
    some = [p for p in projects if c.families(p)]
    n = collections.Counter(x for p in some for x in parts(p))
    beyond = sum(bool(parts(p)) for p in some)
    lengths = collections.Counter(linked_claude_length(p) for p in some)
    return {"with_agent_files": len(some), "more_than_instructions": beyond,
            "parts_that_stay_behind": sum(bool(parts(p) & STAY_BEHIND) for p in some), "parts": dict(n.most_common()),
            "names": {key: lengths[key] for key in ("claude_under_200", "claude_200_or_more")}}


if __name__ == "__main__":
    raw = pathlib.Path(sys.argv[1])
    _, _, both = load_sample(raw)
    out = {key: tally(projects) for key, projects in both.items()}
    save_counts(raw, "parts.json", out)
    print(json.dumps(out, indent=1))
