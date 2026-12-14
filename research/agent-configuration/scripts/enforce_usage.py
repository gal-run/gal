#!/usr/bin/env python3
"""Fetch the arXiv entries on language-model agents that use the word "enforce", and draw a fixed sample to code by
sense (measurement M9 of question E001).

Question E001 asks which kinds of enforcement exist. One part of the answer is how the word is used where agents are
studied. This script stores, per submission year, every computer-science entry whose abstract mentions both an agent
and "enforce" (enforce, enforces, enforced, enforcing, enforcement, enforceable), with two mechanical labels anyone can
recompute from the stored text (the same rules as question 001's arxiv_entries.py):

  literal       a form of "enforce" occurs in the title or abstract (arXiv's search stems words);
  llm_context   the title or abstract mentions large language models or LLM-based agents (arxiv_entries.LLM_CONTEXT).

Then it draws the sample to code: among the entries with both labels, the SAMPLE per year whose SHA-256 of the arXiv id
(without version) is lowest. Anyone can redraw it from the stored ids; nobody chose it. For each sampled entry it keeps
the window of about 170 characters on each side of the first use of the word, which the coders read.

arXiv metadata (titles and abstracts) is released under CC0, so storing it is allowed.

Usage (from research/agent-configuration):
  python3 scripts/enforce_usage.py --out E001-what-kinds-of-enforcement/data/enforce-usage-YYYYMMDD.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from arxiv_entries import CS_CATS, LLM_CONTEXT, NS, clean, get, now  # noqa: E402

QUERY = ('(abs:enforce OR abs:enforces OR abs:enforced OR abs:enforcing OR abs:enforcement OR abs:enforceable) AND '
         '(abs:agent OR abs:agents OR abs:agentic)')
LITERAL = re.compile(r"\benforc(?:e|es|ed|ing|ement|ements|eable|eability)\b", re.I)
YEARS = (2025, 2026)
SAMPLE = 100
WINDOW = 170


def fetch(year: int) -> dict:
    q = f"{QUERY} AND {CS_CATS} AND submittedDate:[{year}01010000 TO {year}12312359]"
    entries, start, total = [], 0, None
    while total is None or start < total:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": q, "start": start, "max_results": 200, "sortBy": "submittedDate", "sortOrder": "ascending"})
        root = ET.fromstring(get(url))
        total = int(root.findtext("{http://a9.com/-/spec/opensearch/1.1/}totalResults") or 0)
        page = root.findall("a:entry", NS)
        for e in page:
            cat = e.find("arxiv:primary_category", NS)
            title, abstract = clean(e.findtext("a:title", namespaces=NS)), clean(e.findtext("a:summary", namespaces=NS))
            text = f"{title} {abstract}"
            entries.append({"id": clean(e.findtext("a:id", namespaces=NS)).rsplit("/abs/", 1)[-1],
                            "published": clean(e.findtext("a:published", namespaces=NS)),
                            "primary_category": cat.attrib.get("term") if cat is not None else None,
                            "title": title, "abstract": abstract,
                            "literal": bool(LITERAL.search(text)), "llm_context": bool(LLM_CONTEXT.search(text))})
        time.sleep(3.1)  # arXiv API terms: one request every three seconds
        if not page:
            break
        start += len(page)
    return {"query": q, "at": now(), "total_results": total, "fetched": len(entries), "entries": entries}


def draw(entries: list[dict]) -> list[dict]:
    """The SAMPLE eligible entries with the lowest SHA-256 of their versionless id, each with its window."""
    def key(e: dict) -> str:
        return hashlib.sha256(re.sub(r"v\d+$", "", e["id"]).encode()).hexdigest()
    rows = []
    for e in sorted((e for e in entries if e["literal"] and e["llm_context"]), key=key)[:SAMPLE]:
        text = f"{e['title']}. {e['abstract']}"
        m = LITERAL.search(text)
        rows.append({"id": e["id"], "title": e["title"], "rank_key": key(e)[:16],
                     "window": text[max(0, m.start() - WINDOW):m.end() + WINDOW]})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = {"started": now(), "categories": CS_CATS, "literal_rule": LITERAL.pattern, "llm_context_rule": LLM_CONTEXT.pattern,
           "sample_per_year": SAMPLE, "window": WINDOW, "years": {}}
    for y in YEARS:
        r = fetch(y)
        r["sample"] = draw(r["entries"])
        out["years"][str(y)] = r
        eligible = sum(e["literal"] and e["llm_context"] for e in r["entries"])
        print(f"{y}: total {r['total_results']} fetched {r['fetched']} literal+llm {eligible} sampled {len(r['sample'])}",
              file=sys.stderr, flush=True)
    out["finished"] = now()
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
