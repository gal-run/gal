#!/usr/bin/env python3
"""Counts the answers of ask.py and compares them with P = 2^-m.

    python3 study/count.py data/answers.json data/summary.json [again]     again: the wider intervals of the repetition, and all models together"""
import json, math, sys

def share(k, n, z=1.959964):  # Wilson
    p, d = k / n, 1 + z * z / n; mid, half = (p + z * z / 2 / n) / d, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return {"right": k, "of": n, "percent": round(100 * p, 1), "from": round(100 * (mid - half), 1), "to": round(100 * (mid + half), 1)}

def main(answers, out, again=""):
    rows = [r for r in json.load(open(answers)) if r["valid"]]; table = {}; names = sorted({r["model"] for r in rows})
    for name in names + ["all"] * bool(again):
        for c in ("0", "1", "2", "3", "4", "hidden"):
            some = [(q, r["answers"].get(q["module"])) for r in rows if r["condition"] == c and name in (r["model"], "all") for q in r["questions"]]
            if not some: continue
            m = 4 if c == "hidden" else int(c); s = share(sum(a == q["names"][q["right"]] for q, a in some), len(some), *([2.8653] if again and name != "all" else [])); limit = 100 / 2 ** m; s |= {"missing bits": m, "limit": limit, "limit inside the interval": s["from"] <= limit <= s["to"]}
            # a gate that knows one bit more: it lets an answer through only if it is in the half (of what was left open) that holds the right one
            if 1 <= m:
                size = 2 ** (m - 1); passed = [(q, a) for q, a in some if a in q["names"][q["right"] // size * size:][:size]]
                if passed: s["with a gate of one bit"] = share(sum(a == q["names"][q["right"]] for q, a in passed), len(passed)) | {"limit": 100 / size}
            s["outside of what was received"] = sum(a not in q["names"][q["right"] // 2 ** m * 2 ** m:][:2 ** m] for q, a in some)
            table.setdefault(name, {})[c] = s
    json.dump(table, open(out, "w"), indent=1); print(f"{'model':8}{'missing':>9}{'limit':>8}{'right':>12}{'share':>8}  interval        gate of one bit")
    for name, t in table.items():
        for c, s in t.items(): g = s.get("with a gate of one bit"); print(f"{name:8}{c:>9}{s['limit']:>7.1f}%{s['right']:>5} of {s['of']:<4}{s['percent']:>6}%  {s['from']}-{s['to']}" + ("" if s["limit inside the interval"] else "  OUTSIDE") + (f"      {g['percent']}% ({g['from']}-{g['to']}), limit {g['limit']:.0f}%" if g else ""))

if __name__ == "__main__": main(*sys.argv[1:])
