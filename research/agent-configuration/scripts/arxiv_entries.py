#!/usr/bin/env python3
"""Fetch every arXiv entry behind a phrase count, so the count can be checked paper by paper.

Measurement M2 of question 001. term_usage.py (M1) only counts; this script stores, for each (term, year), the id,
title, abstract, categories and submission date of every matching computer-science entry, plus two mechanical
labels that anyone can recompute from the stored text:

  literal_phrase  the phrase (or a listed inflection of it) occurs verbatim in the title or abstract. arXiv's search
                  stems words, so "agent configuration" also matches "configuring agents"; this flag says which
                  entries use the phrase itself.
  llm_context     the title or abstract mentions large language models or LLM-based agents (keyword list below).
                  It separates the LLM-agent sense from older senses (multi-agent systems, reinforcement learning,
                  robotics). It is a rule, not a judgement; its agreement with an independent coder is reported in
                  the paper.

arXiv metadata (titles and abstracts) is released under CC0, so storing it is allowed.

Usage (from research/agent-configuration):
  python3 scripts/arxiv_entries.py --out 001-what-is-it-called/data/arxiv-entries-YYYYMMDD.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

CS_CATS = "(cat:cs.SE OR cat:cs.AI OR cat:cs.CL OR cat:cs.LG OR cat:cs.MA OR cat:cs.HC)"
UA = {"User-Agent": "term-usage-research/0.1 (public research script)"}
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}

# The umbrella candidates of section 2.4, with the literal forms that count as "the phrase itself".
TERMS = {
    "agent configuration": r"\bagent(?:ic|s)?[- ]configurations?\b",
    "agent customization": r"\bagent(?:ic|s)?[- ]customi[sz]ations?\b",
    "harness configuration": r"\bharness[- ]configurations?\b",
    "agent extensions": r"\bagent(?:ic|s)?[- ]extensions?\b",
    "agent setup": r"\bagent(?:ic|s)?[- ]set[- ]?ups?\b",
    "AI configuration": r"\bAI[- ]configurations?\b",
}
YEARS = (2025, 2026)

# Mentions that place an entry in the LLM-agent sense. Kept short and visible on purpose.
LLM_CONTEXT = re.compile(
    r"\b(LLMs?|large language models?|language models?|foundation models?|GPT[- ]?\d|ChatGPT|Claude|Gemini|"
    r"Codex|Copilot|Cursor|coding agents?|AI agents?|LLM[- ]based|agentic|prompts?|MCP|Model Context Protocol|"
    r"AGENTS\.md|CLAUDE\.md|system prompts?)\b",
    re.I,
)


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url: str, retries: int = 4) -> bytes:
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as exc:  # keep the failure visible, retry with backoff
            if attempt == retries - 1:
                raise
            print(f"  retry {attempt + 1} after {exc!r}", file=sys.stderr)
            time.sleep(6 * (attempt + 1))
    raise RuntimeError("unreachable")


def clean(s: str | None) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def fetch(term: str, year: int) -> dict:
    q = f'all:"{term}" AND {CS_CATS} AND submittedDate:[{year}01010000 TO {year}12312359]'
    entries, start, total = [], 0, None
    while total is None or start < total:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": q, "start": start, "max_results": 200, "sortBy": "submittedDate",
             "sortOrder": "ascending"})
        root = ET.fromstring(get(url))
        total = int(root.findtext("{http://a9.com/-/spec/opensearch/1.1/}totalResults") or 0)
        page = root.findall("a:entry", NS)
        for e in page:
            cat = e.find("arxiv:primary_category", NS)
            title, abstract = clean(e.findtext("a:title", namespaces=NS)), clean(e.findtext("a:summary", namespaces=NS))
            text = f"{title} {abstract}"
            entries.append({
                "id": clean(e.findtext("a:id", namespaces=NS)).rsplit("/abs/", 1)[-1],
                "published": clean(e.findtext("a:published", namespaces=NS)),
                "primary_category": cat.attrib.get("term") if cat is not None else None,
                "title": title,
                "abstract": abstract,
                "literal_phrase": bool(re.search(TERMS[term], text, re.I)),
                "llm_context": bool(LLM_CONTEXT.search(text)),
            })
        time.sleep(3.1)  # arXiv API terms: one request every three seconds
        if not page:
            break
        start += len(page)
    return {"query": q, "at": now(), "total_results": total, "fetched": len(entries), "entries": entries}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = {"started": now(), "categories": CS_CATS, "terms": {}, "llm_context_rule": LLM_CONTEXT.pattern}
    for term in TERMS:
        out["terms"][term] = {"literal_pattern": TERMS[term], "years": {}}
        for y in YEARS:
            r = fetch(term, y)
            out["terms"][term]["years"][str(y)] = r
            lit = sum(e["literal_phrase"] for e in r["entries"])
            llm = sum(e["llm_context"] for e in r["entries"])
            both = sum(e["literal_phrase"] and e["llm_context"] for e in r["entries"])
            print(f"{term:24} {y}: total {r['total_results']:4} fetched {r['fetched']:4} literal {lit:4} "
                  f"llm {llm:4} both {both:4}",
                  file=sys.stderr)
    out["finished"] = now()
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
