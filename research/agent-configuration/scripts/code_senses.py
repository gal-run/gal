#!/usr/bin/env python3
"""Build the keyword-in-context sheet for measurement M2 and, optionally, have a model code it.

  sheet   writes one row per literal use of a candidate phrase (term, year, arXiv id, title, a window of about 170
          characters on each side of the first use) from the stored arXiv entries.
  code    sends the codebook and the sheet to a model through the Claude Code command line (`claude -p`, subscription
          authentication, model pinned, isolated as CLAUDE below describes) in batches, and writes its labels. This is
          the independent coder B of the paper; coder A's labels were written by the AI assistant that conducted the
          study, reading the same codebook and sheet.
  agree   compares two label files: percentage agreement and Cohen's kappa for the sense, and the confusion table.

Usage (from research/agent-configuration):
  python3 scripts/code_senses.py sheet 001-what-is-it-called/data/arxiv-entries-20261210.json > /tmp/kwic.jsonl
  python3 scripts/code_senses.py code /tmp/kwic.jsonl --model claude-sonnet-5-5 > /tmp/senses-coder-b.tsv
  python3 scripts/code_senses.py agree 001-what-is-it-called/data/senses-coder-a-20261210.tsv /tmp/senses-coder-b.tsv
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

CODEBOOK = Path(__file__).with_name("codebook-sense.md")
SENSES, CODING = frozenset("CSMO"), frozenset("yn")

# The model reads third-party text (arXiv titles and abstracts), so the call is fenced by controls that hold whatever
# that text says: no tools, no MCP servers, no settings, hooks, plugins, skills, slash commands or instruction files
# (CLAUDE.md, AGENTS.md), no saved session, an empty working directory, and only well-formed labels for the rows sent
# are kept. Admin-managed policy settings, where a machine has them, still apply. Even so the model is told what Claude
# Code tells every session: the date, the platform, the (empty) working directory and the signed-in account. Run with
# Claude Code 2.1.322; an older version may lack some of these flags, and then the call fails rather than runs unfenced.
CLAUDE = ["claude", "-p", "--tools", "", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}', "--safe-mode",
          "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence",
          "--permission-mode", "dontAsk"]


def row_key(term: str, arxiv_id: str) -> str:
    return f"{term[:12].replace(' ', '_')}-{arxiv_id}"


def sense_counts(entries: dict, labels: dict):
    """Yield (term, year, arXiv hits, literal uses, Counter of senses, C uses in coding-agent entries)."""
    for term, v in entries["terms"].items():
        for year, r in v["years"].items():
            keys = [row_key(term, e["id"]) for e in r["entries"] if e["literal_phrase"]]
            senses = Counter(labels[k][0] for k in keys if k in labels)
            coding_c = sum(1 for k in keys if labels.get(k) == ("C", "y"))
            yield term, year, r["total_results"], len(keys), senses, coding_c


def sheet(entries_file: str) -> int:
    d = json.load(open(entries_file, encoding="utf-8"))
    for term, v in d["terms"].items():
        pat = re.compile(v["literal_pattern"], re.I)
        for year, r in v["years"].items():
            for e in r["entries"]:
                if not e["literal_phrase"]:
                    continue
                text = e["title"] + " || " + e["abstract"]
                m = pat.search(text)
                a, b = max(0, m.start() - 170), min(len(text), m.end() + 170)
                row = {"row": row_key(term, e["id"]), "term": term, "year": year, "id": e["id"],
                       "title": e["title"],
                       "kwic": ("…" if a else "") + text[a:b] + ("…" if b < len(text) else "")}
                print(json.dumps(row, ensure_ascii=False))
    return 0


def parse_labels(stdout: str, rows: set[str]) -> dict[str, str]:
    """The model's labels: `row<TAB>sense<TAB>coding` lines for the rows sent, with the codebook's values. Every other
    line is ignored, and a row given two different labels counts as unanswered."""
    got: dict[str, str] = {}
    for ln in stdout.splitlines():
        parts = [p.strip() for p in ln.split("\t")]
        if len(parts) != 3 or parts[0] not in rows:
            continue
        row, sense, coding = parts[0], parts[1].upper(), parts[2].lower()
        if sense in SENSES and coding in CODING:
            label = f"{row}\t{sense}\t{coding}"
            got[row] = label if got.get(row, label) == label else ""
    return {k: v for k, v in got.items() if v}


def code(sheet_file: str, model: str, batch: int) -> int:
    rows = [json.loads(line) for line in open(sheet_file, encoding="utf-8") if line.strip()]
    book = CODEBOOK.read_text(encoding="utf-8")
    for i in range(0, len(rows), batch):
        chunk = rows[i:i + batch]
        lines = "\n".join(f"{r['row']}\t{r['title']}\t{r['kwic']}" for r in chunk)
        prompt = (f"{book}\n\n## Rows to code ({len(chunk)})\n\nEach row: row id, title, window.\n\n{lines}\n\n"
                  "Answer with exactly one output line per row as the codebook says, and nothing else.")
        with tempfile.TemporaryDirectory() as empty:
            out = subprocess.run([*CLAUDE, "--model", model], input=prompt, capture_output=True, text=True,
                                 timeout=900, cwd=empty)
        if out.returncode != 0:
            print(f"batch {i // batch + 1}: claude exited with {out.returncode}: {out.stderr.strip()[:2000]}",
                  file=sys.stderr)
            return 1
        got = parse_labels(out.stdout, {r["row"] for r in chunk})
        for r in chunk:
            print(got.get(r["row"], f"{r['row']}\t?\t?"), flush=True)
        print(f"batch {i // batch + 1}: {sum(r['row'] in got for r in chunk)}/{len(chunk)} coded", file=sys.stderr)
    return 0


def load(path: str) -> dict:
    out = {}
    for ln in open(path, encoding="utf-8"):
        parts = ln.rstrip("\n").split("\t")
        if len(parts) == 3:
            out[parts[0]] = (parts[1].strip().upper(), parts[2].strip().lower())
    return out


def kappa(pairs: list[tuple[str, str]]) -> float:
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def agree(a_file: str, b_file: str) -> int:
    a, b = load(a_file), load(b_file)
    common = sorted(set(a) & set(b))
    for idx, name in ((0, "sense"), (1, "coding-agent")):
        pairs = [(a[k][idx], b[k][idx]) for k in common]
        po = sum(x == y for x, y in pairs) / len(pairs)
        print(f"{name}: n={len(pairs)} agreement={po:.3f} kappa={kappa(pairs):.3f}")
        print("  confusion (A->B):", dict(Counter(f"{x}->{y}" for x, y in pairs if x != y)))
    return 0


def table(entries_file: str, labels_file: str) -> int:
    """Per term and year: arXiv hits, literal uses, and the senses of the literal uses (Markdown)."""
    d = json.load(open(entries_file, encoding="utf-8"))
    print("| Term | Year | arXiv hits | literal uses | C configuration layer | S setup | M multi-agent | O other "
          "| C share of literal uses | C in coding-agent entries |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for term, year, hits, n, s, coding_c in sense_counts(d, load(labels_file)):
        share = f"{s['C'] / n:.0%}" if n else "–"
        print(f"| {term} | {year} | {hits} | {n} | {s['C']} | {s['S']} | {s['M']} | {s['O']} | {share} | {coding_c} |")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sheet"); s.add_argument("entries")
    c = sub.add_parser("code"); c.add_argument("sheet"); c.add_argument("--model", required=True)
    c.add_argument("--batch", type=int, default=60)
    g = sub.add_parser("agree"); g.add_argument("a"); g.add_argument("b")
    t = sub.add_parser("table"); t.add_argument("entries"); t.add_argument("labels")
    args = ap.parse_args()
    if args.cmd == "sheet":
        return sheet(args.entries)
    if args.cmd == "code":
        return code(args.sheet, args.model, args.batch)
    if args.cmd == "table":
        return table(args.entries, args.labels)
    return agree(args.a, args.b)


if __name__ == "__main__":
    sys.exit(main())
