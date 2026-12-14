#!/usr/bin/env python3
"""Code measurement M10 of question 005: what each candidate standard defines.

The same commands as code_composition.py (sheet, show, find, check, code, agree), with question 005's codebook, its 23
items, and a candidate standard (C1 to C17) in the place of an agent. `sheet` reads the stored M10 file only; `find` and
`check` read the specification text kept by `standards.py --keep-text` (one C<n>.txt per candidate).

Usage (from research/agent-configuration):
  python3 scripts/code_standards.py sheet 005-who-standardizes-what/data/standards-20261214.json > /tmp/m10-sheet.jsonl
  python3 scripts/code_standards.py code /tmp/m10-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m10-coder-b.tsv
  python3 scripts/code_standards.py agree 005-who-standardizes-what/data/standards-coder-a-20261214.tsv /tmp/m10-coder-b.tsv
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import code_composition as study  # noqa: E402
from code_mechanisms import row_id, rows_of  # noqa: E402
from code_senses import CLAUDE  # noqa: E402
from standards import ITEMS  # noqa: E402

study.CODEBOOK = Path(__file__).with_name("codebook-standards.md")
# item: (no 002 kinds, its codes besides not-documented, and the code for a text that could not be read)
study.DIMENSIONS = {item: ((), ("defines", "leaves-open"), "no-text") for item in ITEMS}


def sheet(m10_file: str, _unused: str | None = None) -> int:
    d = json.load(open(m10_file, encoding="utf-8"))
    for cand, rec in d["candidates"].items():
        for item, k in rec["items"].items():
            print(json.dumps({"row": row_id(cand, item), "agent": cand, "dimension": item, "codes": study.codes_of(item),
                              "002": {}, "count": k["count"], "snippets": k["snippets"]}, ensure_ascii=False))
    return 0


def ask(cand: str, chunk: list[dict], prompt: str, model: str, key) -> bool:
    """One blind `claude -p` call, from an empty directory, for one candidate's rows. Each answer line `x<TAB>code` is
    kept when key(x, code) names a row; prints `row<TAB>code` per row ('?' when unanswered, or answered twice
    differently) and returns False if claude fails."""
    with tempfile.TemporaryDirectory() as empty:
        out = subprocess.run([*CLAUDE, "--model", model], input=prompt, capture_output=True, text=True,
                             timeout=900, cwd=empty)
    if out.returncode != 0:
        print(f"{cand}: claude exited with {out.returncode}: {out.stderr.strip()[:2000]}", file=sys.stderr)
        return False
    got: dict[str, str] = {}
    for ln in out.stdout.splitlines():
        p = [x.strip().strip("`") for x in ln.split("\t")]
        row = key(p[0], p[1].lower()) if len(p) == 2 else None
        if row:
            c = p[1].lower()
            got[row] = c if got.get(row, c) == c else ""  # two different answers for one row leave it uncoded
    for r in chunk:
        print(f"{r['row']}\t{got.get(r['row']) or '?'}", flush=True)
    print(f"{cand}: {sum(1 for v in got.values() if v)}/{len(chunk)} coded", file=sys.stderr)
    return True


def code(sheet_file: str, model: str) -> int:
    """Coder B, one candidate per call: the codebook and the candidate's rows, isolated as in code_composition.py."""
    book = study.CODEBOOK.read_text(encoding="utf-8")
    by: dict[str, list[dict]] = {}
    for r in rows_of(sheet_file):
        by.setdefault(r["agent"], []).append(r)
    for cand, chunk in by.items():
        lines = "\n\n".join(f"ROW {r['dimension']} (windows: {r['count']})\n" + "\n".join(f"- {s}" for s in r["snippets"])
                            for r in chunk)
        prompt = (f"{book}\n\n## Rows to code: {cand} ({len(chunk)} rows)\n\nEach row gives its item, how many windows of "
                  f"the specification's text matched the item's marker, and up to five of them.\n\n{lines}\n\nAnswer "
                  "with exactly one line per row and nothing else: `item<TAB>code`, the item written exactly as after "
                  "ROW, the code one of defines, leaves-open, not-documented, no-text.")

        def key(item: str, c: str, cand: str = cand) -> str | None:
            item = item.split("|")[-1]
            return row_id(cand, item) if item in study.DIMENSIONS and c in study.codes_of(item) else None

        if not ask(cand, chunk, prompt, model, key):
            return 1
    return 0


ADOPTION = """Code whether each agent's documentation says the agent supports a standard. For each row you get the
standard, the agent, and windows of the agent's documentation around the standard's name.

- `supports`: the documentation says the agent implements, speaks, reads, loads or can be used through the standard
  (it can run as an ACP agent or client, it starts language servers over LSP, it runs in or reads a dev container
  configuration).
- `mentions`: the standard is named, but not as something the agent supports: another product's feature, a comparison,
  a link, an unrelated sense of the same letters (ACP as an access-control policy, LSP as anything but the Language
  Server Protocol)."""
ADOPT_CODES = ("supports", "mentions")


def adopt_sheet(m10_file: str, agents_text: str) -> int:
    """One row per (candidate, agent) where the agent's M8 text names a candidate that question 001 did not code."""
    from code_mechanisms import windows
    d = json.load(open(m10_file, encoding="utf-8"))
    for cand, rec in d["candidates"].items():
        if cand.split()[0] in ("C1", "C2", "C3", "C4"):  # coded by question 001 (M4), with two coders
            continue
        for agent in rec.get("named_by_agents", {}):
            text = (Path(agents_text) / (agent.split()[0] + ".txt")).read_text(encoding="utf-8", errors="replace")
            wins = windows(text, rec["name_pattern"], 220)
            print(json.dumps({"row": f"{cand.split()[0]}|{agent.split()[0]}", "candidate": cand, "agent": agent,
                              "count": len(wins), "snippets": wins[:5]}, ensure_ascii=False))
    return 0


def adopt_code(sheet_file: str, model: str) -> int:
    by: dict[str, list[dict]] = {}
    for r in rows_of(sheet_file):
        by.setdefault(r["candidate"], []).append(r)
    for cand, chunk in by.items():
        lines = "\n\n".join(f"ROW {r['row']} ({r['agent']}, windows: {r['count']})\n" +
                            "\n".join(f"- {s}" for s in r["snippets"]) for r in chunk)
        prompt = (f"{ADOPTION}\n\n## Rows to code: {cand} ({len(chunk)} rows)\n\n{lines}\n\nAnswer with exactly one "
                  "line per row and nothing else: `row<TAB>code`, the row written exactly as after ROW, the code "
                  "supports or mentions.")
        rows = {r["row"] for r in chunk}
        if not ask(cand, chunk, prompt, model, lambda row, c: row if row in rows and c in ADOPT_CODES else None):
            return 1
    return 0


def adopt_agree(a_file: str, b_file: str) -> int:
    from code_senses import kappa
    a, b = study.load(a_file), study.load(b_file)
    common = sorted(set(a) & set(b))
    pairs = [(a[k], b[k]) for k in common]
    print(f"adoption: n={len(pairs)} agreement={sum(x == y for x, y in pairs) / len(pairs):.3f} kappa={kappa(pairs):.3f}")
    for k in common:
        if a[k] != b[k]:
            print(f"  {k}\tA={a[k]}\tB={b[k]}")
    return 0


study.sheet, study.code = sheet, code
study.__doc__ = __doc__ + """
Adoption, for the candidates question 001 did not code (C5 onwards), one row per agent whose M8 text names it:
  python3 scripts/code_standards.py adopt-sheet 005-who-standardizes-what/data/standards-20261214.json /tmp/m8-text > /tmp/m10-adopt.jsonl
  python3 scripts/code_standards.py adopt-code /tmp/m10-adopt.jsonl --model claude-sonnet-5-5 > /tmp/m10-adopt-coder-b.tsv
  python3 scripts/code_standards.py adopt-agree 005-who-standardizes-what/data/adoption-coder-a-20261214.tsv /tmp/m10-adopt-coder-b.tsv
"""

if __name__ == "__main__":
    cmd, rest = sys.argv[1:2], sys.argv[2:]
    if cmd == ["sheet"] and len(rest) == 1:  # M10's sheet needs no 002 file
        sys.exit(sheet(rest[0]))
    if cmd == ["adopt-sheet"] and len(rest) == 2:
        sys.exit(adopt_sheet(*rest))
    if cmd == ["adopt-code"] and len(rest) == 3 and rest[1] == "--model":
        sys.exit(adopt_code(rest[0], rest[2]))
    if cmd == ["adopt-agree"] and len(rest) == 2:
        sys.exit(adopt_agree(*rest))
    sys.exit(study.main())
