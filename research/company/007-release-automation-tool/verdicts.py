#!/usr/bin/env python3
"""Recompute the amendment 2 verdicts from the captured requests, not from the run's own summary. python3 -I verdicts.py DATA_DIR [--tex OUT]"""
import json, re, sys, urllib.parse
from collections import Counter

ESC = re.compile(r"\\([|{}@\[\]()<>#\\*_~])")          # LinkedIn's little text format: a backslash before each reserved character

def text_of(r):
    p, body = r["path"], r["body"]
    form = lambda k: urllib.parse.parse_qs(body, keep_blank_values=True).get(k, [""])[0]
    if "createRecord" in p: return "bluesky", json.loads(body)["record"]["text"]
    if p.endswith("/rest/posts"): return "linkedin", json.loads(body)["commentary"]
    if p.endswith("/2/tweets"): return "x", json.loads(body)["text"]
    if p.endswith("/threads"): return "threads", form("text")
    if p.endswith("/feed"): return "facebook", form("message")
    return None

def verdicts(run, writes, texts):
    seen = [t for t in map(text_of, writes) if t]
    out = {"platforms": run["platforms"], "posts": len(seen)}
    unescape = lambda p, s: ESC.sub(r"\1", s) if p == "linkedin" else s
    strict = {p: all(any(s == t for q, s in seen if q == p) for t in texts) for p in run["platforms"]}
    amended = {p: all(any(unescape(p, s) == t for q, s in seen if q == p) for t in texts) for p in run["platforms"]}
    out["H3b_as_registered"], out["H3b_amended"] = strict, amended
    out["H3b_holds_as_registered"], out["H3b_holds_amended"] = all(strict.values()), all(amended.values())
    per = Counter(p for p, _ in seen)
    before = [w for t in run["texts"].values() for w in t["writes_before_publish"]]
    out["H4b_holds"] = not before and all(per[p] == len(texts) for p in run["platforms"])
    out["H4c_holds"] = all(not t["writes_after_repeat"] for t in run["texts"].values()) and all(per[p] == len(texts) for p in run["platforms"])
    return out

def load(d):
    run = json.load(open(f"{d}/observed-20261222.json"))
    writes = [json.loads(l) for l in open(f"{d}/captured-writes-20261222.jsonl")]
    texts = json.load(open(f"{d}/texts.json"))
    return run, writes, texts

if __name__ == "__main__":
    v = verdicts(*load(sys.argv[1]))
    if "--tex" in sys.argv:
        ok = lambda d: str(sum(d.values()))
        w = {"Platforms": str(len(v["platforms"])), "Posts": str(v["posts"]), "Strict": ok(v["H3b_as_registered"]), "Amended": ok(v["H3b_amended"])}
        open(sys.argv[sys.argv.index("--tex") + 1], "w").write("".join(f"\\newcommand{{\\Obs{k}}}{{{x}}}\n" for k, x in w.items()))
    print(json.dumps(v, indent=1))
