#!/usr/bin/env python3
"""Counts for measurements A, D, I, N and O of study 014. Only counts leave this script, never a project's text.

    python3 count.py RAW_DIR SAMPLE_DIR ../data/counts-20261223.json     # RAW_DIR from collect.py, SAMPLE_DIR is study 008's raw samples"""
import difflib, json, pathlib, random, re, statistics, sys

from collect import SEED, samples

INSTRUCTIONS = ("AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md")
BAN = r"(?:never|do not|don['’]t|must not|mustn['’]t|may not|not allowed to|forbidden to)"
NEAR = r"[^.;:|\n]{0,40}?"
SECRET = r"\b(?:secrets?|credentials?|passwords?|private keys?|api keys?|tokens?|\.env)\b"
PLACE = r"(?:`[^`\s]*[/.*][^`]*`|\b(?:generated|vendored|lock) ?(?:files?|code|sources?)\b|\bfiles? (?:by hand|manually|under|in|outside|directly)\b)"
ACTIONS = [  # a verb, then something a computer can see it act on, in the same clause
    rf"(?:force[- ]push|push|merge|rebase|commit)\b{NEAR}(?:\b(?:main|master|branch(?:es)?|remote|upstream|--force|without)\b|{SECRET}|{PLACE})",
    rf"(?:amend|force[- ]push)\b",
    rf"(?:use|call)\s+(?:the |any |a |bare |plain )*`(?:git|npm|npx|pnpm|yarn|bun|pip|uv|docker|make|cargo|go|sudo|rm|gh)\b[^`]*`",
    rf"(?:run|execute|invoke)\s+(?:the |any |a |bare |plain |raw |directly )*`(?:[a-z][\w.-]*|\./\S+)(?: [^`]*)?`(?= (?:directly|command|without|in|on|from|or|to|unless|for|yourself|here|manually)|[.,;:)]|\s*$)",
    r"(?:run|execute|start|invoke)\s+(?:the |any |a |full |whole )*(?:\w+ ){0,2}(?:commands?|scripts?|servers?|builds?|migrations?|test suite|tests)\b",
    rf"(?:edit|modify|change|touch|overwrite|delete|remove|rename|move|hand-edit|write to|write in)\b{NEAR}{PLACE}",
    rf"(?:create|add)\b (?:a |any |new |extra |separate |another |top-level |test )*(?:files?|folders?|director(?:y|ies)|branch(?:es)?|worktrees?)\b(?! extension)",
    rf"(?:read|open|print|log|expose|paste|upload|send|share|echo|commit|hardcode)\b{NEAR}{SECRET}",
    rf"(?:install|publish|deploy|release|download|connect)\b{NEAR}(?:`[^`]+`|\b(?:packages?|dependenc(?:y|ies)|globally|production|without|to npm|to the (?:network|internet|server))\b)",
]
BANNED = re.compile(rf"\b{BAN}\b[*_`]{{0,3}} (?:ever |directly |manually |just |also |try to |attempt to )?(?:{'|'.join(ACTIONS)})", re.I)
FENCE = re.compile(r"```.*?(?:```|\Z)", re.S)


def lines(text):
    return [s.strip() for s in FENCE.sub("", text).split("\n") if s.strip()]


def bans(text):
    """Lines that forbid an action on something a computer can see: a file, a command, a branch, a server."""
    return [s for s in lines(text) if BANNED.search(s)]


def has_control(p):
    """A shared settings file of the project that can refuse: Claude Code's permission rules, hooks or sandbox."""
    try:
        s = json.loads(p["texts"].get(".claude/settings.json") or "{}")
    except ValueError:
        return False
    if not isinstance(s, dict):
        return False
    rules = s.get("permissions") if isinstance(s.get("permissions"), dict) else {}
    box = s.get("sandbox") if isinstance(s.get("sandbox"), dict) else {}
    hooks = s.get("hooks") if isinstance(s.get("hooks"), dict) else {}
    return bool(rules.get("deny") or rules.get("ask") or "PreToolUse" in hooks or box.get("enabled"))


def other_control_files(p):
    """Places where another agent's controls can sit; only the names were collected, so this is an upper bound."""
    return bool({".codex", ".gemini", ".opencode", "opencode.json", ".cursor"} & set(p["root"]))


def blocks(text):
    """Paragraphs and list items of at least 60 characters, without their markers and with single spaces."""
    parts = re.split(r"\n\s*\n|\n(?=\s*(?:[-*+]|\d+[.)])\s)", FENCE.sub("", text))
    clean = (re.sub(r"\s+", " ", re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", b)).strip() for b in parts)
    return {b for b in clean if len(b) >= 60 and not b.startswith(("#", "|", "@"))}


def alike(a, b):
    if min(len(a), len(b)) / max(len(a), len(b)) < .74:
        return False
    m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return m.real_quick_ratio() >= .85 and m.quick_ratio() >= .85 and m.ratio() >= .85


def organisation(o):
    own = {r["name"]: set().union(*(blocks(o["texts"][s]) for s in r["files"].values())) for r in o["projects"] if r["files"]}
    names, shared, drifted = sorted(own), set(), 0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            same = own[a] & own[b]
            shared |= same
            drifted += sum(any(alike(x, y) for y in own[b] - same) for x in own[a] - same)
    return {"projects": len(o["projects"]), "with_files": len(own), "shared": len(shared), "drifted": drifted}


def controls(projects):
    out = {}
    for n in ("popular", "ordinary"):
        mine = [p for p in projects if p["sample"] == n]
        ban = [p for p in mine if any(bans(p["texts"].get(f, "")) for f in INSTRUCTIONS)]
        out[n] = {"with_instructions": len(mine), "write_a_ban": len(ban), "of_those_with_a_control": sum(map(has_control, ban)),
                  "of_those_another_agents_settings_folder": sum(not has_control(p) and other_control_files(p) for p in ban), "any_control": sum(map(has_control, mine)),
                  "median_bans_per_project": statistics.median(sum(len(bans(p["texts"].get(f, ""))) for f in INSTRUCTIONS) for p in ban) if ban else 0}
    return out


def cost(projects):
    """The size of the largest instruction file of each project, which an agent may get on every task."""
    sizes = sorted(max(len(p["texts"].get(f, "")) for f in INSTRUCTIONS) for p in projects)
    q = lambda x: sizes[int(x * (len(sizes) - 1))]
    return {"projects": len(sizes), "characters": {"median": q(.5), "p90": q(.9), "largest": sizes[-1]}, "tokens_estimate": {"median": q(.5) // 4, "p90": q(.9) // 4, "largest": sizes[-1] // 4}}


def main(raw, folder, out):
    projects = [p for p in samples(folder) if any(p["texts"].get(f, "").strip() for f in INSTRUCTIONS)]
    result = {"controls": controls(projects), "cost": cost(projects)}
    if (raw / "gitlab.json").exists():
        g = [p for p in json.load(open(raw / "gitlab.json")) if p["read"]]
        result["gitlab"] = {"read": len(g), "with_agent_files": sum(bool(p["agent_files"]) for p in g), "stars_from_to": [g[-1]["stars"], g[0]["stars"]]}
    if (raw / "orgs.json").exists():
        rows = [organisation(o) for o in json.load(open(raw / "orgs.json"))]
        two = [r for r in rows if r["with_files"] >= 2]
        result["organisations"] = {"drawn": len(rows), "two_or_more_projects_with_files": len(two), "share_a_block": sum(r["shared"] > 0 for r in two),
                                   "of_those_drifted": sum(r["drifted"] > 0 for r in two if r["shared"]), "drifted_at_all": sum(r["drifted"] > 0 for r in two),
                                   "median_projects_with_files": statistics.median(r["with_files"] for r in two) if two else 0, "rows": rows}
    if (raw / "owners.json").exists():
        result["owners"] = json.load(open(raw / "owners.json"))["counts"]
    text = json.dumps(result, indent=1)
    out.write_text(text + "\n")
    print(json.dumps({k: ({x: y for x, y in v.items() if x != "rows"} if isinstance(v, dict) else v) for k, v in result.items()}, indent=1))


def hand(folder, n=40, seed=SEED + 1):
    """The lines to read by hand: hits, and misses that hold a word of refusal, drawn with the study's seed."""
    hits, misses = [], []
    for p in samples(folder):
        for f in INSTRUCTIONS:
            for s in lines(p["texts"].get(f, "")):
                (hits if BANNED.search(s) else misses).append(s)
    misses = [s for s in misses if re.search(r"\b(?:never|not|don['’]t|avoid|forbidden|only|without)\b", s, re.I)]
    r = random.Random(seed)
    return r.sample(hits, n), r.sample(misses, n), len(hits), len(misses)


if __name__ == "__main__":
    if sys.argv[1] == "hand":
        h, m, a, b = hand(pathlib.Path(sys.argv[2]))
        print(f"hits {a}, misses with a word of refusal {b}\n")
        for t, rows in (("HIT", h), ("MISS", m)):
            for i, s in enumerate(rows, 1):
                print(t, i, s[:210])
    else:
        main(*map(pathlib.Path, sys.argv[1:4]))
