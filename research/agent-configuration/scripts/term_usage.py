#!/usr/bin/env python3
"""Count how often candidate names for "the thing you write to shape an AI agent" are used.

Three public, unauthenticated-or-read-only sources, each queried with the exact phrase:

  arxiv   export.arxiv.org API, computer-science categories only, per submission year.
  hn      Hacker News via the Algolia API (stories and comments), per calendar year.
  github  GitHub repository search (name, description, README), all time. Needs `gh` signed in
          (read-only search); skipped with --no-github.

Output: one JSON file with every raw count, the exact query sent, the UTC time of the request and
the first titles returned for arXiv 2026, so a reader can judge in which sense a phrase is used.

A count is phrase usage in ANY sense. "agent configuration" also matches papers on multi-agent
reinforcement learning; the sample titles are kept so that is visible, not hidden.

Usage (from research/agent-configuration):
  python3 scripts/term_usage.py --out 001-what-is-it-called/data/term-usage-YYYYMMDD.json
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

TERMS = [
    # the whole set (umbrella candidates)
    "agent configuration",
    "agentic configuration",
    "harness configuration",
    "agent customization",
    "agent extensions",
    "agent setup",
    "AI configuration",
    # practice words
    "harness engineering",
    "context engineering",
    "agent harness",
    # one mechanism, sometimes used for the whole
    "context files",
    "custom instructions",
    "agent instructions",
    "rules files",
    "agent rules",
    "agent manifest",
    "agentic coding manifest",
    "agent skills",
    "agent plugins",
    "agent settings",
]

YEARS = [2024, 2025, 2026]
CS_CATS = "(cat:cs.SE OR cat:cs.AI OR cat:cs.CL OR cat:cs.LG OR cat:cs.MA OR cat:cs.HC)"
UA = {"User-Agent": "term-usage-research/0.1 (public research script)"}


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url: str, retries: int = 3) -> bytes:
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as exc:  # keep the failure visible, retry with backoff
            if attempt == retries - 1:
                raise
            print(f"  retry {attempt + 1} after {exc!r}", file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("unreachable")


def arxiv(term: str, year: int | None, sample: int = 0) -> dict:
    q = f'all:"{term}" AND {CS_CATS}'
    if year:
        q += f" AND submittedDate:[{year}01010000 TO {year}12312359]"
    # max_results=0 makes the API answer HTTP 500 (observed 2026-12-10), so ask for at least one entry.
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q, "start": 0, "max_results": max(sample, 1)})
    try:
        body = get(url).decode("utf-8", "replace")
    except Exception as exc:
        time.sleep(3.1)
        return {"query": q, "at": now(), "count": None, "error": repr(exc)[:300]}
    m = re.search(r"<opensearch:totalResults[^>]*>(\d+)<", body)
    titles = [re.sub(r"\s+", " ", t).strip()
              for t in re.findall(r"<entry>.*?<title>(.*?)</title>", body, re.S)][:sample]
    time.sleep(3.1)  # arXiv API terms: one request every three seconds
    return {"query": q, "at": now(), "count": int(m.group(1)) if m else None, "sample_titles": titles}


def hn(term: str, year: int | None) -> dict:
    params = {"query": f'"{term}"', "advancedSyntax": "true", "hitsPerPage": 0}
    if year:
        start = int(datetime(year, 1, 1, tzinfo=timezone.utc).timestamp())
        end = int(datetime(year + 1, 1, 1, tzinfo=timezone.utc).timestamp())
        params["numericFilters"] = f"created_at_i>={start},created_at_i<{end}"
    url = "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode(params)
    try:
        data = json.loads(get(url))
    except Exception as exc:
        return {"query": params, "at": now(), "count": None, "error": repr(exc)[:300]}
    time.sleep(0.5)
    return {"query": params, "at": now(), "count": data.get("nbHits")}


def github(term: str) -> dict:
    q = f'"{term}" in:name,description,readme'
    out = subprocess.run(
        ["gh", "api", "-X", "GET", "search/repositories", "-f", f"q={q}", "-f", "per_page=1", "--jq", ".total_count"],
        capture_output=True, text=True)
    time.sleep(2.5)  # search API: 30 requests per minute
    if out.returncode != 0:
        return {"query": q, "at": now(), "count": None, "error": out.stderr.strip()[:300]}
    return {"query": q, "at": now(), "count": int(out.stdout.strip())}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-github", action="store_true")
    args = ap.parse_args()
    use_gh = not args.no_github and shutil.which("gh") is not None

    result = {"started": now(), "terms": {}, "notes": [
        "arXiv: computer-science categories only; counts by submission year (2026 is a partial year).",
        "HN: stories and comments; Algolia exact-phrase search.",
        "GitHub: repository search over name, description and README; all time.",
        "All counts are phrase usage in any sense; read sample_titles before drawing a conclusion.",
    ]}
    for term in TERMS:
        print(f"{term} ...", file=sys.stderr)
        row = {"arxiv": {}, "hn": {}}
        for y in YEARS:
            row["arxiv"][str(y)] = arxiv(term, y, sample=8 if y == 2026 else 0)
            row["hn"][str(y)] = hn(term, y)
        row["arxiv"]["all"] = arxiv(term, None)
        row["hn"]["all"] = hn(term, None)
        if use_gh:
            row["github_repos"] = github(term)
        result["terms"][term] = row
    result["finished"] = now()
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(f"wrote {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
