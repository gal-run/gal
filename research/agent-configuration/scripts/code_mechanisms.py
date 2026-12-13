#!/usr/bin/env python3
"""Code measurement M6 of question 002: which configuration mechanisms each agent documents.

  sheet   writes one row per (agent, kind) from the stored M6 file: the marker's count and its kept snippets.
  show    prints one agent's rows compactly for the coder: the count and each kept snippet, trimmed around the marker.
  evidence  coder A's search aid: for each kind, a stricter pattern for the mechanism's DEFINITION (DEFINE below) is run
          over an agent's documentation text kept with `mechanisms.py --keep-text`, and the best few matches are printed,
          those naming a path, file or key and a verb of writing it first. It decides nothing; the coder reads.
  find    prints the windows around any pattern in an agent's kept text, for a search the DEFINE patterns do not cover.
  check   checks coder A's file against the codebook and the kept text: every row coded once with a valid code, every
          `yes` with a name, a where and an evidence of at most 25 words that occurs in the agent's kept text, compared
          with Markdown marks (backticks, asterisks) removed and white space collapsed.
  code    sends the codebook and the sheet to a model through the Claude Code command line (`claude -p`, subscription
          authentication, model pinned, isolated as in code_senses.py), one agent per call, and writes its codes. This
          is the independent coder B; coder A's codes are written by the AI assistant that conducted the study, from the
          same codebook and snippets, searching the agent's kept documentation text where the snippets do not settle it.
  agree   compares two code files on the rows both coded: agreement and Cohen's kappa for `yes` against not `yes`, and
          for the three codes; prints the disagreements to settle.
  tally   counts a coded file by kind: agents coded `yes` and `built-in`, and the agents' own names for the mechanism,
          each reduced to its first name (the text before a semicolon, without parentheses, lower case, a plural made
          singular), so "Skills" and "skills (SKILL.md)" count as one name. A rough measure of how far vocabularies differ.

A row with no marker hit is in the sheet too, so the coders see it, and code it `no` unless the agent's own name for
the mechanism was found elsewhere in its text (coder A searches for it).

Usage (from research/agent-configuration):
  python3 scripts/code_mechanisms.py sheet 002-what-are-the-parts/data/mechanisms-20261213.json > /tmp/m6-sheet.jsonl
  python3 scripts/code_mechanisms.py show /tmp/m6-sheet.jsonl "V8 Cline"
  python3 scripts/code_mechanisms.py code /tmp/m6-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m6-coder-b.tsv
  python3 scripts/code_mechanisms.py agree 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv /tmp/m6-coder-b.tsv
  python3 scripts/code_mechanisms.py tally 002-what-are-the-parts/data/mechanisms-coded-20261213.tsv
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from code_senses import CLAUDE, kappa  # noqa: E402  (the same isolated `claude -p` call and kappa)

CODEBOOK = Path(__file__).with_name("codebook-mechanisms.md")

# What a definition of each kind looks like in documentation: file names, folders, keys and frontmatter fields a user
# writes. Wider than any one agent's spelling, narrower than mechanisms.py's markers. Matched without regard to case.
DEFINE = {
    "instruction-file": r"\b(?:AGENTS|CLAUDE|GEMINI|QWEN|KIMI|AGENT|CONVENTIONS|CRUSH|WARP|ZED)\.md\b|copilot-instructions\.md|"
                        r"\.goosehints|\.rules\b|custom instructions|project instructions|instructions file",
    "scoped-rule": r"applyTo|\bglobs?\s*:|fileMatch|path-specific|path-scoped|\bpaths\s*:|alwaysApply|\.cursor/rules|"
                   r"\.clinerules|\.kilocode/rules|\.windsurf/rules|\.kiro/steering|conditional rules?|rules? director",
    "skill": r"SKILL\.md|/skills/|skills directory|agent skills",
    "command": r"custom (?:slash )?commands?|\.prompt\.md|commands/[\w*.-]*|/commands\b|workflows/|prompt files?|"
               r"saved prompts?|reusable prompts?",
    "memory": r"MEMORY\.md|/memory\b|/remember\b|memory (?:file|tool|bank|director)|memories (?:are|file)|auto[- ]?memory|"
              r"persistent memory|long-term memory",
    "system-prompt": r"system prompt|SYSTEM\.md|output styles?|append-system-prompt|--system-prompt|systemPrompt|"
                     r"developer_instructions|base_instructions",
    "mcp-server": r"mcpServers|mcp_servers|mcp\.json|\bmcp add\b|\"mcp\"\s*:|\[mcp|context_servers|MCP servers? (?:can|are) "
                  r"(?:be )?(?:added|configured)|add (?:an? )?MCP server",
    "tool-selection": r"allowed[-_]?tools|disallowed[-_]?tools|excludeTools|coreTools|enabled_tools|disabled_tools|"
                      r"\btools\s*:\s*\[|\"tools\"\s*:|tool (?:allow|deny)list|allowedTools|toolsets?",
    "lsp-server": r"\bLSP\b|language servers?",
    "settings-file": r"settings\.json|settings\.local\.json|config\.toml|config\.ya?ml|config\.jsonc?|opencode\.jsonc?|"
                     r"settings\.ya?ml|\.\w+/config\b",
    "permission": r"\"?permissions\"?\s*[:={]|\"allow\"\s*:|\"deny\"\s*:|approval[_ ]?(?:policy|mode)|auto[- ]?approv|"
                  r"allow ?list|deny ?list|trusted folders?|--yolo|prefix_rule|permission rules?",
    "sandbox": r"sandbox",
    "hook": r"PreToolUse|PostToolUse|BeforeTool|AfterTool|hooks?\.json|\"hooks\"\s*:|\[hooks|lifecycle hooks?|"
            r"hook (?:script|command)s?|hooks (?:run|are|let|can)",
    "ignore-file": r"\.(?:gemini|cursor|codeium|aider|cline|kilocode|qwen|ai|copilot|roo|kiro|claude|codex|amp|zed|"
                   r"goose|opencode|factory|droid|crush|kimi|pi|openhands|hermes|mistral|vibe)ignore\b|\.aiexclude|"
                   r"content exclusion|exclude(?:d)? (?:paths|files) from",
    "managed-policy": r"managed[- ](?:settings|policy|policies|configuration)|requirements\.toml|enterprise polic|"
                      r"admin(?:istrator)?[- ](?:polic|controls?|settings|enforced)|organi[sz]ation[- ](?:polic|settings)|"
                      r"system-?wide (?:settings|config)|/etc/[\w-]+",
    "subagent": r"sub-?agents?|custom agents?|agents/[\w*.-]+\.(?:md|toml|ya?ml|json)|\.agent\.md|agent definitions?",
    "mode": r"custom modes?|chat ?modes?|\.chatmode\.md|customModes|\.roomodes|\.kilocodemodes|agent profiles?|"
            r"\bprofiles?\b",
    "model-choice": r"--model\b|\"model\"\s*:|\bmodel\s*=|/model\b|default model|model selection|model:\s",
    "plugin": r"plugins?|extensions?|marketplaces?",
}
PLACE = re.compile(r"`[^`]{2,60}`|[\w.~-]*/[\w*.{}-]+|\.\w{2,5}\b")
VERB = re.compile(r"\b(?:creat\w*|add\w*|defin\w*|configur\w*|place\w*|put|writ\w*|set|edit\w*|stor\w*|load\w*)\b", re.I)
CODES = ("yes", "built-in", "no")


def row_id(agent: str, kind: str) -> str:
    return f"{agent.split()[0]}|{kind}"


def sheet(m6_file: str) -> int:
    d = json.load(open(m6_file, encoding="utf-8"))
    parts = {k: v["part"] for k, v in d["kinds"].items()}
    for agent, rec in d["agents"].items():
        for kind, k in rec["kinds"].items():
            print(json.dumps({"row": row_id(agent, kind), "agent": agent, "kind": kind, "part": parts.get(kind, ""),
                              "count": k["count"], "snippets": k["snippets"]}, ensure_ascii=False))
    return 0


def rows_of(sheet_file: str) -> list[dict]:
    return [json.loads(ln) for ln in open(sheet_file, encoding="utf-8") if ln.strip()]


def show(sheet_file: str, agent: str, width: int, top: int) -> int:
    for r in rows_of(sheet_file):
        if r["agent"] != agent and r["row"].split("|")[0] != agent:
            continue
        print(f"## {r['row']} ({r['part']}) hits={r['count']}")
        for s in r["snippets"][:top]:
            mid = len(s) // 2
            print("  -", s[max(0, mid - width):mid + width])
    return 0


def text_of(text_dir: str, agent: str) -> str:
    """An agent's documentation text kept by `mechanisms.py --keep-text` (agent given as "V8" or "V8 Cline")."""
    return (Path(text_dir) / (agent.split()[0] + ".txt")).read_text(encoding="utf-8")


def windows(text: str, pattern: str, width: int) -> list[str]:
    """The distinct whitespace-collapsed windows of `width` characters either side of each match."""
    return list(dict.fromkeys(re.sub(r"\s+", " ", text[max(0, m.start() - width):m.end() + width]).strip()
                              for m in re.finditer(pattern, text, re.I)))


def evidence(text_dir: str, agent: str, kinds: list[str], top: int, width: int) -> int:
    text = text_of(text_dir, agent)
    for kind in kinds or list(DEFINE):
        wins = windows(text, DEFINE[kind], width)
        wins.sort(key=lambda w: -(bool(PLACE.search(w)) + bool(VERB.search(w))))
        print(f"## {agent.split()[0]}|{kind} strict={len(wins)}")
        for w in wins[:top]:
            print("  -", w)
    return 0


def find(text_dir: str, agent: str, pattern: str, top: int, width: int) -> int:
    wins = windows(text_of(text_dir, agent), pattern, width)
    print(f"## {agent.split()[0]} /{pattern}/ windows={len(wins)}")
    for w in wins[:top]:
        print("  -", w)
    return 0


def flat(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[`*]", "", s)).strip()


def coded_rows(coded: str):
    """The fields of each data line of a coded file; comment lines, the header line and blank lines are skipped."""
    for ln in open(coded, encoding="utf-8"):
        if not ln.startswith(("#", "row\t")) and ln.strip():
            yield ln.rstrip("\n").split("\t")


def check(coded: str, sheet_file: str, text_dir: str) -> int:
    rows = [r["row"] for r in rows_of(sheet_file)]
    seen: Counter = Counter()
    texts: dict[str, str] = {}
    bad = []
    for p in coded_rows(coded):
        row, c = p[0], (p[1] if len(p) > 1 else "")
        seen[row] += 1
        if row not in rows or c not in CODES or len(p) != 6:
            bad.append(f"{row}: unknown row, bad code or not 6 fields ({len(p)})")
            continue
        if c != "yes":
            continue
        name, where, ev = p[2], p[3], p[4]
        if not name or not where or not ev:
            bad.append(f"{row}: yes without name, where or evidence")
            continue
        if len(flat(ev).split()) > 25:
            bad.append(f"{row}: evidence of {len(flat(ev).split())} words")
        agent = row.split("|")[0]
        if agent not in texts:
            texts[agent] = flat(text_of(text_dir, agent))
        if flat(ev) not in texts[agent]:
            bad.append(f"{row}: evidence not found verbatim: {ev[:90]}")
    bad += [f"{r}: coded {seen[r]} times" for r in rows if seen[r] != 1]
    print("\n".join(bad) or f"ok: {len(rows)} rows, {len(seen)} coded")
    return 1 if bad else 0


def parse_codes(stdout: str, rows: set[str]) -> dict[str, str]:
    """`row<TAB>code` lines for the rows sent, with a code from CODES; a row given two different codes is unanswered."""
    got: dict[str, str] = {}
    for ln in stdout.splitlines():
        p = [x.strip() for x in ln.split("\t")]
        if len(p) == 2 and p[0] in rows and p[1].lower() in CODES:
            c = p[1].lower()
            got[p[0]] = c if got.get(p[0], c) == c else ""
    return {k: v for k, v in got.items() if v}


def code(sheet_file: str, model: str) -> int:
    book = CODEBOOK.read_text(encoding="utf-8")
    by_agent: dict[str, list[dict]] = {}
    for r in rows_of(sheet_file):
        by_agent.setdefault(r["agent"], []).append(r)
    for agent, chunk in by_agent.items():
        lines = "\n\n".join(f"ROW {r['row']} (marker hits: {r['count']})\n" + "\n".join(f"- {s}" for s in r["snippets"])
                            for r in chunk)
        prompt = (f"{book}\n\n## Rows to code: {agent} ({len(chunk)} rows)\n\nEach row gives the row id, how often the "
                  f"kind's marker occurs in the agent's documentation, and up to five snippets of it.\n\n{lines}\n\n"
                  "Answer with exactly one line per row, `row<TAB>code` (code: yes, built-in or no), and nothing else.")
        with tempfile.TemporaryDirectory() as empty:
            out = subprocess.run([*CLAUDE, "--model", model], input=prompt, capture_output=True, text=True,
                                 timeout=900, cwd=empty)
        if out.returncode != 0:
            print(f"{agent}: claude exited with {out.returncode}: {out.stderr.strip()[:2000]}", file=sys.stderr)
            return 1
        got = parse_codes(out.stdout, {r["row"] for r in chunk})
        for r in chunk:
            print(f"{r['row']}\t{got.get(r['row'], '?')}", flush=True)
        print(f"{agent}: {len(got)}/{len(chunk)} coded", file=sys.stderr)
    return 0


def load(path: str) -> dict[str, str]:
    """Row -> code from a TSV whose first two columns are row and code; comment and header lines are skipped."""
    out = {}
    for ln in open(path, encoding="utf-8"):
        p = ln.rstrip("\n").split("\t")
        if len(p) >= 2 and not ln.startswith("#") and p[1].strip().lower() in CODES:
            out[p[0].strip()] = p[1].strip().lower()
    return out


def agree(a_file: str, b_file: str) -> int:
    a, b = load(a_file), load(b_file)
    common = sorted(set(a) & set(b))
    for name, f in (("yes vs not yes", lambda c: "yes" if c == "yes" else "not"), ("three codes", lambda c: c)):
        pairs = [(f(a[k]), f(b[k])) for k in common]
        po = sum(x == y for x, y in pairs) / len(pairs)
        print(f"{name}: n={len(pairs)} agreement={po:.3f} kappa={kappa(pairs):.3f}")
    print("confusion (A->B):", dict(Counter(f"{a[k]}->{b[k]}" for k in common if a[k] != b[k])))
    for k in common:
        if a[k] != b[k]:
            print(f"  {k}\tA={a[k]}\tB={b[k]}")
    return 0


def first_name(name: str) -> str:
    n = re.sub(r"\(.*?\)", "", name.split(";")[0]).strip().lower()
    return re.sub(r"(?<!s)s$", "", re.sub(r"ies$", "y", n))


def tally(coded: str) -> int:
    yes: Counter = Counter()
    builtin: Counter = Counter()
    names: dict[str, Counter] = {}
    for p in coded_rows(coded):
        kind = p[0].split("|")[1]
        if p[1] == "built-in":
            builtin[kind] += 1
        if p[1] == "yes":
            yes[kind] += 1
            names.setdefault(kind, Counter())[first_name(p[2])] += 1
    print("kind\tyes\tbuilt-in\tnames\tcommonest")
    for kind in sorted(yes, key=lambda k: (-yes[k], k)):
        top = ", ".join(f"{n} {c}" for n, c in names[kind].most_common(3))
        print(f"{kind}\t{yes[kind]}\t{builtin[kind]}\t{len(names[kind])}\t{top}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sheet"); s.add_argument("m6")
    w = sub.add_parser("show"); w.add_argument("sheet"); w.add_argument("agent"); w.add_argument("--width", type=int, default=150)
    w.add_argument("--top", type=int, default=5)
    e = sub.add_parser("evidence"); e.add_argument("text_dir"); e.add_argument("agent"); e.add_argument("kinds", nargs="*")
    e.add_argument("--top", type=int, default=2); e.add_argument("--width", type=int, default=110)
    f = sub.add_parser("find"); f.add_argument("text_dir"); f.add_argument("agent"); f.add_argument("pattern")
    f.add_argument("--top", type=int, default=3); f.add_argument("--width", type=int, default=110)
    k = sub.add_parser("check"); k.add_argument("coded"); k.add_argument("sheet"); k.add_argument("text_dir")
    c = sub.add_parser("code"); c.add_argument("sheet"); c.add_argument("--model", required=True)
    g = sub.add_parser("agree"); g.add_argument("a"); g.add_argument("b")
    t = sub.add_parser("tally"); t.add_argument("coded")
    args = ap.parse_args()
    if args.cmd == "sheet":
        return sheet(args.m6)
    if args.cmd == "show":
        return show(args.sheet, args.agent, args.width, args.top)
    if args.cmd == "evidence":
        return evidence(args.text_dir, args.agent, args.kinds, args.top, args.width)
    if args.cmd == "find":
        return find(args.text_dir, args.agent, args.pattern, args.top, args.width)
    if args.cmd == "check":
        return check(args.coded, args.sheet, args.text_dir)
    if args.cmd == "code":
        return code(args.sheet, args.model)
    if args.cmd == "tally":
        return tally(args.coded)
    return agree(args.a, args.b)


if __name__ == "__main__":
    sys.exit(main())
