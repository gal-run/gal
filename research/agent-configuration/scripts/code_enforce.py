#!/usr/bin/env python3
"""Code measurement M9 of question E001: the sense of "enforce" in each sampled arXiv entry.

  sheet   writes one row per sampled entry (year|arXiv id, title, window) from the stored M9 file.
  code    coder B: the codebook and the rows to a model through `claude -p`, isolated as in code_senses.py, in batches.
  agree   agreement and Cohen's kappa between two coded files, with the disagreements listed.
  table   the count of each settled code per year.
  share   among uses about a rule for an agent, the share coded E per year, with intervals and a test between years.

Usage (from research/agent-configuration):
  python3 scripts/code_enforce.py sheet E001-what-kinds-of-enforcement/data/enforce-usage-20261214.json > /tmp/m9-sheet.jsonl
  python3 scripts/code_enforce.py code /tmp/m9-sheet.jsonl --model claude-sonnet-5-5 > /tmp/m9-coder-b.tsv
  python3 scripts/code_enforce.py agree E001-what-kinds-of-enforcement/data/enforce-coded-20261214.tsv /tmp/m9-coder-b.tsv
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from code_senses import CLAUDE, kappa  # noqa: E402

CODEBOOK = Path(__file__).with_name("codebook-enforce.md")
CODES = ("D", "L", "F", "E", "X", "P", "U", "O")


def sheet(m9: str) -> int:
    for year, r in json.load(open(m9, encoding="utf-8"))["years"].items():
        for s in r["sample"]:
            print(json.dumps({"row": f"{year}|{s['id']}", "title": s["title"], "window": s["window"]}, ensure_ascii=False))
    return 0


def rows_of(path: str) -> list[dict]:
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def code(sheet_file: str, model: str, batch: int) -> int:
    book = CODEBOOK.read_text(encoding="utf-8")
    rows = rows_of(sheet_file)
    for i in range(0, len(rows), batch):
        chunk = rows[i:i + batch]
        lines = "\n\n".join(f"ROW {r['row']}\nTITLE {r['title']}\nWINDOW {r['window']}" for r in chunk)
        prompt = (f"{book}\n\n## Rows to code ({len(chunk)})\n\n{lines}\n\nAnswer with exactly one line per row and nothing "
                  f"else: `row<TAB>code`, the row written exactly as after ROW, the code one of {', '.join(CODES)}.")
        with tempfile.TemporaryDirectory() as empty:
            out = subprocess.run([*CLAUDE, "--model", model], input=prompt, capture_output=True, text=True, timeout=900, cwd=empty)
        if out.returncode != 0:
            print(f"batch {i}: claude exited with {out.returncode}: {out.stderr.strip()[:2000]}", file=sys.stderr)
            return 1
        valid = {r["row"] for r in chunk}
        got: dict[str, str] = {}
        for ln in out.stdout.splitlines():
            p = [x.strip().strip("`") for x in ln.split("\t")]
            c = p[1].upper() if len(p) == 2 else ""
            if p[0] in valid and c in CODES:
                got[p[0]] = c if got.get(p[0], c) == c else ""  # a row given two different codes stays unanswered
        for r in chunk:
            print(f"{r['row']}\t{got.get(r['row']) or '?'}", flush=True)
        print(f"batch {i}: {sum(1 for v in got.values() if v)}/{len(chunk)} coded", file=sys.stderr)
    return 0


def load(path: str) -> dict[str, str]:
    out = {}
    for line in open(path, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2 and p[1] in CODES:
            out[p[0]] = p[1]
    return out


def agree(a_file: str, b_file: str) -> int:
    a, b = load(a_file), load(b_file)
    common = sorted(set(a) & set(b))
    pairs = [(a[k], b[k]) for k in common]
    print(f"codes: n={len(pairs)} agreement={sum(x == y for x, y in pairs) / len(pairs):.3f} kappa={kappa(pairs):.3f}")
    print("confusion (A, B):", sorted(Counter(p for p in pairs if p[0] != p[1]).items(), key=lambda kv: -kv[1]))
    for k in common:
        if a[k] != b[k]:
            print(f"  {k}\tA={a[k]}\tB={b[k]}")
    return 0


def table(coded: str) -> int:
    by_year: dict[str, Counter] = {}
    for k, c in load(coded).items():
        by_year.setdefault(k.split("|")[0], Counter())[c] += 1
    for year, cnt in sorted(by_year.items()):
        print(year, " ".join(f"{c}={cnt[c]}" for c in CODES), "n=", sum(cnt.values()))
    return 0


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def share(coded: str) -> int:
    """Among the uses about a rule for an agent (every code but O), the share coded E per year, with a 95% Wilson
    interval, and a two-proportion z test between the first and the last year."""
    by_year: dict[str, list[str]] = {}
    for k, c in load(coded).items():
        if c != "O":
            by_year.setdefault(k.split("|")[0], []).append(c)
    kn = []
    for year, codes in sorted(by_year.items()):
        k, n = codes.count("E"), len(codes)
        lo, hi = wilson(k, n)
        kn.append((k, n))
        print(f"{year} about a rule for an agent n={n} E={k} share={k / n:.3f} 95% [{lo:.3f}, {hi:.3f}]")
    (k1, n1), (k2, n2) = kn[0], kn[-1]
    p = (k1 + k2) / (n1 + n2)
    z = (k2 / n2 - k1 / n1) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    print(f"difference z={z:.2f} two-sided p={math.erfc(abs(z) / math.sqrt(2)):.4f}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sheet"); s.add_argument("m9")
    c = sub.add_parser("code"); c.add_argument("sheet"); c.add_argument("--model", required=True)
    c.add_argument("--batch", type=int, default=25)
    g = sub.add_parser("agree"); g.add_argument("a"); g.add_argument("b")
    t = sub.add_parser("table"); t.add_argument("coded")
    h = sub.add_parser("share"); h.add_argument("coded")
    args = ap.parse_args()
    if args.cmd == "sheet":
        return sheet(args.m9)
    if args.cmd == "code":
        return code(args.sheet, args.model, args.batch)
    if args.cmd == "agree":
        return agree(args.a, args.b)
    if args.cmd == "share":
        return share(args.coded)
    return table(args.coded)


if __name__ == "__main__":
    sys.exit(main())
