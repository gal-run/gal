#!/usr/bin/env python3
"""Code measurement M7 of question 003: what each agent documents about how its configuration composes.

  sheet   writes one row per (agent, dimension) from the stored M7 file: the window count, the kept windows, and what
          question 002 coded for the kinds the dimension concerns (from its settled coded file).
  show    prints one agent's rows for the coder.
  find    prints the windows around any pattern in an agent's kept text (the same as code_mechanisms.py find).
  check   checks coder A's file: every row coded once with a code valid for its dimension, five fields, and an evidence
          of at most 25 words found verbatim in the agent's kept text for every code but `not-documented` and `no-…`.
  code    coder B: the codebook and one agent's rows to a model through `claude -p`, isolated as in code_senses.py.
  agree   agreement and Cohen's kappa between two coded files, on the codes and on documented against not.

Usage (from research/agent-configuration):
  python3 scripts/code_composition.py sheet 003-how-do-the-parts-compose/data/composition-20261214.json \
      002-what-are-the-parts/data/mechanisms-coded-20261213.tsv > /tmp/m7-sheet.jsonl
  python3 scripts/code_composition.py code /tmp/m7-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m7-coder-b.tsv
  python3 scripts/code_composition.py agree 003-how-do-the-parts-compose/data/composition-coded-20261214.tsv /tmp/m7-coder-b.tsv
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from code_mechanisms import coded_rows, find, flat, row_id, rows_of, text_of  # noqa: E402
from code_senses import CLAUDE, kappa  # noqa: E402

CODEBOOK = Path(__file__).with_name("codebook-composition.md")
# dimension: (the 002 kinds it concerns, its codes besides not-documented and its no- code)
DIMENSIONS = {
    "instruction-load": (("instruction-file", "scoped-rule"), ("concatenated", "one-wins"), "no-files"),
    "instruction-conflict": (("instruction-file", "scoped-rule"), ("model-settles", "position", "stated-precedence"),
                             "no-files"),
    "settings-precedence": (("settings-file",), ("ordered", "partial", "one-scope"), "no-settings"),
    "list-merge": (("settings-file", "permission", "tool-selection", "mcp-server"), ("merged", "replaced"), "no-settings"),
    "permission-conflict": (("permission",), ("deny-wins", "ordered-match", "most-specific", "scope-wins"), "no-rules"),
    "managed-precedence": (("managed-policy",), ("absolute", "with-exceptions"), "no-managed"),
    "hook-combination": (("hook",), ("all-run-any-blocks", "all-run", "chain"), "no-hooks"),
    "name-collision": (("skill", "command", "subagent", "mcp-server", "plugin"),
                       ("scope-precedence", "namespaced", "error-or-both"), "no-definitions"),
}


def codes_of(dim: str) -> tuple[str, ...]:
    _, rules, none = DIMENSIONS[dim]
    return (*rules, "not-documented", none)


def documented(code: str) -> bool:
    return code != "not-documented" and not code.startswith("no-")


def sheet(m7_file: str, coded_002: str) -> int:
    m6 = {p[0]: p[1] for p in coded_rows(coded_002)}
    d = json.load(open(m7_file, encoding="utf-8"))
    for agent, rec in d["agents"].items():
        for dim, k in rec.get("dimensions", rec.get("items", {})).items():  # M7 stores dimensions, M8 items
            kinds = DIMENSIONS[dim][0]
            print(json.dumps({"row": row_id(agent, dim), "agent": agent, "dimension": dim, "codes": codes_of(dim),
                              "002": {kd: m6.get(row_id(agent, kd), "?") for kd in kinds},
                              "count": k["count"], "snippets": k["snippets"]}, ensure_ascii=False))
    return 0


def show(sheet_file: str, agent: str, width: int, top: int) -> int:
    for r in rows_of(sheet_file):
        if r["agent"] == agent or r["row"].split("|")[0] == agent:
            print(f"## {r['row']} 002={r['002']} windows={r['count']}")
            for s in r["snippets"][:top]:
                mid = len(s) // 2
                print("  -", s[max(0, mid - width):mid + width])
    return 0


def check(coded: str, sheet_file: str, text_dir: str) -> int:
    rows = {r["row"]: r["dimension"] for r in rows_of(sheet_file)}
    seen: Counter = Counter()
    texts: dict[str, str] = {}
    bad = []
    for p in coded_rows(coded):
        row, c = p[0], (p[1] if len(p) > 1 else "")
        seen[row] += 1
        if row not in rows or c not in codes_of(rows[row]) or len(p) != 5:
            bad.append(f"{row}: unknown row, code not valid for its dimension, or not 5 fields ({len(p)})")
            continue
        if not documented(c):
            continue
        ev = p[3]
        if len(flat(ev).split()) > 25:
            bad.append(f"{row}: evidence of {len(flat(ev).split())} words")
        agent = row.split("|")[0]
        if agent not in texts:
            texts[agent] = flat(text_of(text_dir, agent))
        if not ev or flat(ev) not in texts[agent]:
            bad.append(f"{row}: evidence missing or not found verbatim: {ev[:90]}")
    bad += [f"{r}: coded {seen[r]} times" for r in rows if seen[r] != 1]
    print("\n".join(bad) or f"ok: {len(rows)} rows, {len(seen)} coded")
    return 1 if bad else 0


def code(sheet_file: str, model: str) -> int:
    book = CODEBOOK.read_text(encoding="utf-8")
    by_agent: dict[str, list[dict]] = {}
    for r in rows_of(sheet_file):
        by_agent.setdefault(r["agent"], []).append(r)
    for agent, chunk in by_agent.items():
        lines = "\n\n".join(f"ROW {r['dimension']} (codes: {', '.join(r['codes'])}; question 002 coded {r['002']}; "
                            f"windows: {r['count']})\n" + "\n".join(f"- {s}" for s in r["snippets"]) for r in chunk)
        prompt = (f"{book}\n\n## Rows to code: {agent} ({len(chunk)} rows)\n\nEach row gives its dimension, the codes valid "
                  f"for it, what question 002 coded for the kinds it concerns, how many windows were found, and up to "
                  f"six of them.\n\n{lines}\n\nAnswer with exactly one line per row, using a code valid "
                  "for that row, and nothing else: `dimension<TAB>code`, the dimension written exactly as after ROW.")
        with tempfile.TemporaryDirectory() as empty:
            out = subprocess.run([*CLAUDE, "--model", model], input=prompt, capture_output=True, text=True,
                                 timeout=900, cwd=empty)
        if out.returncode != 0:
            print(f"{agent}: claude exited with {out.returncode}: {out.stderr.strip()[:2000]}", file=sys.stderr)
            return 1
        valid = {r["dimension"]: codes_of(r["dimension"]) for r in chunk}
        got: dict[str, str] = {}
        for ln in out.stdout.splitlines():
            p = [x.strip() for x in ln.split("\t")]
            dim = p[0].split("|")[-1]  # the dimension, also when the model writes the whole row id
            if len(p) == 2 and dim in valid and p[1].lower() in valid[dim]:
                key, c = row_id(agent, dim), p[1].lower()
                got[key] = c if got.get(key, c) == c else ""  # two different answers for one row leave it uncoded
        for r in chunk:
            print(f"{r['row']}\t{got.get(r['row']) or '?'}", flush=True)
        print(f"{agent}: {sum(1 for v in got.values() if v)}/{len(chunk)} coded", file=sys.stderr)
        if len(got) < len(chunk):
            print(f"{agent}: raw answer follows\n{out.stdout[:3000]}", file=sys.stderr)
    return 0


def load(path: str) -> dict[str, str]:
    return {p[0]: p[1] for p in coded_rows(path) if len(p) >= 2 and p[1] != "?"}


def agree(a_file: str, b_file: str) -> int:
    a, b = load(a_file), load(b_file)
    common = sorted(set(a) & set(b))
    for name, f in (("documented vs not", lambda c: documented(c)), ("codes", lambda c: c)):
        pairs = [(f(a[k]), f(b[k])) for k in common]
        po = sum(x == y for x, y in pairs) / len(pairs)
        print(f"{name}: n={len(pairs)} agreement={po:.3f} kappa={kappa(pairs):.3f}")
    for dim in DIMENSIONS:
        ks = [k for k in common if k.endswith("|" + dim)]
        print(f"  {dim}: {sum(a[k] == b[k] for k in ks)}/{len(ks)}")
    for k in common:
        if a[k] != b[k]:
            print(f"  {k}\tA={a[k]}\tB={b[k]}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sheet"); s.add_argument("m7"); s.add_argument("coded_002")
    w = sub.add_parser("show"); w.add_argument("sheet"); w.add_argument("agent")
    w.add_argument("--width", type=int, default=200); w.add_argument("--top", type=int, default=6)
    f = sub.add_parser("find"); f.add_argument("text_dir"); f.add_argument("agent"); f.add_argument("pattern")
    f.add_argument("--top", type=int, default=3); f.add_argument("--width", type=int, default=140)
    k = sub.add_parser("check"); k.add_argument("coded"); k.add_argument("sheet"); k.add_argument("text_dir")
    c = sub.add_parser("code"); c.add_argument("sheet"); c.add_argument("--model", required=True)
    g = sub.add_parser("agree"); g.add_argument("a"); g.add_argument("b")
    args = ap.parse_args()
    if args.cmd == "sheet":
        return sheet(args.m7, args.coded_002)
    if args.cmd == "show":
        return show(args.sheet, args.agent, args.width, args.top)
    if args.cmd == "find":
        return find(args.text_dir, args.agent, args.pattern, args.top, args.width)
    if args.cmd == "check":
        return check(args.coded, args.sheet, args.text_dir)
    if args.cmd == "code":
        return code(args.sheet, args.model)
    return agree(args.a, args.b)


if __name__ == "__main__":
    sys.exit(main())
