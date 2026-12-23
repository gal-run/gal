#!/usr/bin/env python3
"""What can a configuration contain, and how far is that from the limits of physics? python3 study/scale.py RAW data/scale.json     RAW: the folder with popular.json and ordinary.json"""
import json, lzma, math, pathlib, statistics, sys
K, T, C = 1.380649e-23, 300, 299_792_458  # Boltzmann's constant in J/K (exact), a warm room in K, the speed of light in m/s (exact)
PROMPT = 0.24 * 3600                      # J: the median text prompt of Gemini Apps, May 2025, arXiv:2508.15734
WINDOW, VOCABULARY = 1_000_000, 200_000
small = lambda b: 8 * len(lzma.compress(b, format=lzma.FORMAT_RAW, filters=[{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME}]))


def main(raw, out):
    texts = [max(p["texts"].values(), key=len) for s in ("popular", "ordinary") for p in json.loads((pathlib.Path(raw) / f"{s}.json").read_text()) if any(t.strip() for t in p["texts"].values())]
    data = [t.encode() for t in texts]; bits = [small(d) for d in data]; together = small(b"\n".join(data)); median = statistics.median
    window = WINDOW * math.log2(VOCABULARY); erase = K * T * math.log(2); ratio = PROMPT / (window * erase)
    r = {"projects": len(texts), "median characters": median(map(len, texts)), "median bits as written": median(8 * len(d) for d in data), "median bits compressed": median(bits), "bits for each character, one file alone, median": round(median(b / len(t) for b, t in zip(bits, texts)), 2),
         "bits for each character, all files together": round(together / sum(map(len, texts)), 2), "bits that a context can hold": round(window), "smallest energy to erase one bit, J": float(f"{erase:.3g}"), "smallest energy to erase a full context, J": float(f"{window * erase:.3g}"),
         "energy of one median prompt, J": PROMPT, "prompt over full context": float(f"{ratio:.2g}"), "powers of ten to the limit": round(math.log10(ratio), 1), "doublings to the limit": round(math.log2(ratio), 1),
         "years to the limit, doubling every 2.29 and 2.6 years": [round(math.log2(ratio) * y) for y in (2.29, 2.6)], "times better in 30 years, doubling every 2.6 and 2.29 years": [float(f"{2 ** (30 / y):.2g}") for y in (2.6, 2.29)],
         "shortest time for one question to the other side of the Earth and back, ms": round(2 * 20_000_000 / C * 1000)}
    pathlib.Path(out).write_text(json.dumps(r, indent=1) + "\n"); print(json.dumps(r, indent=1))


if __name__ == "__main__": main(*sys.argv[1:])
