#!/usr/bin/env python3
"""Turn the question 001 sense labels into the particle list of simulation 001 (one light per coded use).

Each record is one literal use of one of the six umbrella phrases in one arXiv abstract (M2): the phrase, the arXiv
id, the submission date, the adjudicated sense (C configuration layer, S experimental setup, M multi-agent
structure, O other) and whether the entry is about coding agents. It also carries the counts the captions quote,
including the agreement of the two coders (Cohen's kappa for the sense). Positions and motion in the video are drawn
from these records; nothing else in the scene is data.

Usage (from research/agent-configuration):
  python3 001-what-is-it-called/simulation/four-meanings/prepare.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from code_senses import kappa, load, row_key  # noqa: E402

DATA = HERE.parents[1] / "data"
OUT = HERE / "particles-20261210.json"


def main() -> int:
    entries = json.load(open(DATA / "arxiv-entries-20261210.json", encoding="utf-8"))
    labels = load(str(DATA / "senses-adjudicated-20261210.tsv"))
    uses = []
    for term, v in entries["terms"].items():
        for year, r in v["years"].items():
            for e in r["entries"]:
                key = row_key(term, e["id"])
                if e["literal_phrase"] and key in labels:
                    sense, coding = labels[key]
                    uses.append({"phrase": term, "arxiv": e["id"], "published": e["published"][:10], "year": year,
                                 "sense": sense, "coding_agent": coding == "y"})
    uses.sort(key=lambda u: (u["published"], u["phrase"], u["arxiv"]))
    senses = Counter(u["sense"] for u in uses)
    a, b = (load(str(DATA / f"senses-coder-{c}-20261210.tsv")) for c in ("a", "b-isolated"))
    common = sorted(set(a) & set(b))
    out = {"source": "001-what-is-it-called/data/senses-adjudicated-20261210.tsv and arxiv-entries-20261210.json",
           "uses": len(uses), "abstracts": len({u["arxiv"] for u in uses}), "senses": dict(senses),
           "phrases": dict(Counter(u["phrase"] for u in uses)),
           "configuration_layer_coding_agent": sum(u["sense"] == "C" and u["coding_agent"] for u in uses),
           "kappa_sense": round(kappa([(a[k][0], b[k][0]) for k in common]), 2),
           "first": uses[0]["published"], "last": uses[-1]["published"], "particles": uses}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print({k: v for k, v in out.items() if k != "particles"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
