#!/usr/bin/env python3
"""Measurement M13 of question E003: the rules people write for agents, sampled from a published frame.

The frame is the replication package of Chatlatanagulchai et al., "Agent READMEs" (arXiv 2511.12884): 2,303 agent
context files (CLAUDE.md, AGENTS.md, .github/copilot-instructions.md) in the root of 1,925 repositories with at least
five stars where agentic coding tools contribute. M13 reads only its lists of repositories and paths.

  sample  draws files from each kind in a seeded order, fetches each one pinned to the last commit that touched it,
          splits it into units and draws three units per file. Writes the measurement file (locations, no text) and
          keeps the fetched files in a cache folder.
  sheet   writes one row per drawn unit (the unit's text, rebuilt from the cache) for the coders.

Usage (from research/agent-configuration; FRAME holds agents.csv, claude.csv and copilot-instructions.csv):
  python3 -I scripts/rule_units.py sample FRAME CACHE --per-kind 50 > E003-what-are-the-use-cases/data/rules-sample-20261214.json
  python3 -I scripts/rule_units.py sheet E003-what-are-the-use-cases/data/rules-sample-20261214.json CACHE > /tmp/m13-sheet.jsonl

Fetching uses `gh api -X GET` (read only). Anyone can rebuild the units from the commits in the measurement file.
"""
from __future__ import annotations

import base64
import csv
import hashlib
import json
import random
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

KINDS = {"CLAUDE.md": "claude.csv", "AGENTS.md": "agents.csv", "copilot-instructions.md": "copilot-instructions.csv"}
FRAME_SOURCE = {"repository": "https://github.com/woraamy/Agent-Context-File-Analysis",
                "commit": "77b16a9a53c99efcda1c98c98c4afcd807f7227c", "folder": "datasets/original"}
PER_FILE = 3
SEED = "E003-20261214"


def gh(path: str) -> tuple[int, dict | list | None]:
    """A read-only GET of the GitHub API: (0, json) or (an error code, None)."""
    for attempt in range(3):
        out = subprocess.run(["gh", "api", "-X", "GET", path], capture_output=True, text=True, timeout=60)
        if out.returncode == 0:
            return 0, json.loads(out.stdout)
        err = out.stderr + out.stdout
        if re.search(r"HTTP (404|409|410|451)", err) or ("HTTP 403" in err and "rate limit" not in err):
            return int(re.search(r"HTTP (\d+)", err).group(1)), None
        time.sleep(5 * (attempt + 1))
    return 1, None


def frame(folder: str) -> dict[str, list[dict]]:
    rows = {}
    for kind, name in KINDS.items():
        with open(Path(folder) / name, encoding="utf-8", newline="") as f:
            rs = [{"repository": f"{r['repository_owner']}/{r['repository_name']}", "path": r["file_path"]}
                  for r in csv.DictReader(f)]
        rows[kind] = sorted(rs, key=lambda r: (r["repository"].lower(), r["path"]))
    return rows


LIST_ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+(.*)$")
HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z`*\"(\[])")


def clean(s: str) -> str:
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", s)  # links and images keep their text
    s = re.sub(r"(\*\*|__)(.+?)\1", r"\2", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


def units(text: str) -> list[dict]:
    """Splits a Markdown file into units: one per list item, one per sentence of other prose.

    Skipped: front matter, fenced code, HTML comments, tables and headings (a unit carries its headings as context).
    A unit is kept if it has at least 20 characters and three words."""
    out, heads, buf, start = [], [], [], 0
    kind = None  # "item" or "para"

    def flush():
        nonlocal buf, kind
        if buf:
            body = clean(" ".join(buf))
            parts = [body] if kind == "item" else SENTENCE.split(body)
            for p in parts:
                if len(p) >= 20 and len(re.findall(r"[A-Za-z]{2,}", p)) >= 3:
                    out.append({"line": start, "heading": " > ".join(h for _, h in heads), "text": p})
        buf, kind = [], None

    lines = text.splitlines()
    i, fence, comment = 0, None, False
    if lines and lines[0].strip() == "---":
        j = next((k for k in range(1, len(lines)) if lines[k].strip() == "---"), None)
        if j is not None:
            i = j + 1
    for n in range(i, len(lines)):
        ln = lines[n]
        st = ln.strip()
        if fence:
            if st.startswith(fence):
                fence = None
            continue
        if comment:
            comment = "-->" not in st
            continue
        if st.startswith("```") or st.startswith("~~~"):
            flush(); fence = st[:3]; continue
        if st.startswith("<!--"):
            flush(); comment = "-->" not in st; continue
        h = HEADING.match(ln)
        if h:
            flush()
            level = len(h.group(1))
            heads = [x for x in heads if x[0] < level] + [(level, clean(h.group(2)))]
            continue
        if not st or st.startswith("|") or re.fullmatch(r"[-*_=]{3,}", st):
            flush(); continue
        m = LIST_ITEM.match(ln)
        if m:
            flush(); kind, buf, start = "item", [m.group(2)], n + 1; continue
        if kind is None:
            kind, start = "para", n + 1
        buf.append(st)
    flush()
    return out


def sample(folder: str, cache: str, per_kind: int) -> int:
    Path(cache).mkdir(parents=True, exist_ok=True)
    rows = frame(folder)
    result = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "frame": FRAME_SOURCE,
              "frame_files": {k: len(v) for k, v in rows.items()}, "seed": SEED, "per_kind": per_kind,
              "per_file": PER_FILE, "kinds": {}, "files": []}
    for kind, rs in rows.items():
        order = rs[:]
        random.Random(f"{SEED}|{kind}").shuffle(order)
        tried, found, attrition = 0, 0, Counter()
        for r in order:
            if found == per_kind:
                break
            tried += 1
            code, commits = gh(f"repos/{r['repository']}/commits?path={r['path']}&per_page=1")
            if code or not commits:
                attrition[f"no commit (HTTP {code})" if code else "file no longer present"] += 1
                continue
            commit = commits[0]["sha"]
            code, meta = gh(f"repos/{r['repository']}/contents/{r['path']}?ref={commit}")
            if code or not isinstance(meta, dict) or meta.get("encoding") != "base64":
                # the last commit to touch the path removed it: the file was deleted after the frame was made
                attrition["deleted since the frame was made" if code == 404 else f"not read (HTTP {code})" if code
                          else "not a file"] += 1
                continue
            text = base64.b64decode(meta["content"]).decode("utf-8", errors="replace")
            us = units(text)
            if len(us) < PER_FILE:
                attrition[f"fewer than {PER_FILE} units"] += 1
                continue
            # keyed by content: a symlink (CLAUDE.md -> AGENTS.md) reports its own blob hash, shared by every
            # symlink with the same target, but returns its target's content
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            (Path(cache) / f"{digest}.md").write_text(text, encoding="utf-8", newline="")
            pick = sorted(random.Random(f"{SEED}|{kind}|{r['repository']}|{digest}").sample(range(len(us)), PER_FILE))
            result["files"].append({"kind": kind, "repository": r["repository"], "path": r["path"], "commit": commit,
                                    "sha256": digest, "units_total": len(us),
                                    "units": [{"index": k, "line": us[k]["line"]} for k in pick]})
            found += 1
            print(f"{kind}: {found}/{per_kind} ({tried} tried)", file=sys.stderr)
        result["kinds"][kind] = {"tried": tried, "found": found, "attrition": dict(attrition)}
    result["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    json.dump(result, sys.stdout, indent=1)
    print()
    return 0


def sheet(measurement: str, cache: str) -> int:
    m = json.load(open(measurement, encoding="utf-8"))
    for f in m["files"]:
        with open(Path(cache) / f"{f['sha256']}.md", encoding="utf-8", newline="") as fh:
            us = units(fh.read())
        for u in f["units"]:
            got = us[u["index"]]
            assert got["line"] == u["line"], (f["repository"], u)
            print(json.dumps({"row": f"{f['kind']}|{f['repository']}|{u['index']}", "heading": got["heading"],
                              "unit": got["text"][:700]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["sample"] and len(a) >= 3:
        n = int(a[a.index("--per-kind") + 1]) if "--per-kind" in a else 50
        sys.exit(sample(a[1], a[2], n))
    if a[:1] == ["sheet"] and len(a) == 3:
        sys.exit(sheet(a[1], a[2]))
    sys.exit(__doc__)
