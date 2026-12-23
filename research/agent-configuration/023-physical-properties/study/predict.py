#!/usr/bin/env python3
"""What will the next version of the model do? A straight line through the five versions of data/age.json, on the scale of log odds, one step per version.     python3 study/predict.py"""
import json, math, pathlib
DATA = pathlib.Path(__file__).resolve().parents[1] / "data"; T = 3.182  # 95%, three degrees of freedom
def next_one(rows):
    y = [math.log(r["right"] / (r["of"] - r["right"])) for r in rows]; n = len(y); assert n == 5; x = range(n); mx, my = sum(x) / n, sum(y) / n; sxx = sum((a - mx) ** 2 for a in x)
    slope = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx; rest = math.sqrt(sum((b - my - slope * (a - mx)) ** 2 for a, b in zip(x, y)) / (n - 2)); at = my + slope * (n - mx); wide = T * rest * math.sqrt(1 + 1 / n + (n - mx) ** 2 / sxx)
    return [round(100 / (1 + math.exp(-v)), 1) for v in (at, at - wide, at + wide)]
if __name__ == "__main__":
    p, low, high = next_one(list(json.loads((DATA / "age.json").read_text())["real"].values()))
    out = {"written down": "2026-12-23", "for": "the first version of Claude Opus after 5.6", "real decisions guessed right, percent": p, "from": low, "to": high, "made-up decisions with two bits missing, at most, percent": 25.0}
    (DATA / "next.json").write_text(json.dumps(out, indent=1) + "\n"); print(out)
