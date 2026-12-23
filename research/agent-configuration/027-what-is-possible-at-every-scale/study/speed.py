#!/usr/bin/env python3
"""How long the reader needs for a file: python3 study/speed.py data/speed.json     Python's own TOML reader and the checks of study 024. The median of 2,000 readings."""
import json, pathlib, statistics, sys, tempfile, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "025-which-file-holds-the-form/study"))
import others  # adds the format
from files import CONFIGURATIONS, WRITE
from folder import items

r = {}; f = pathlib.Path(tempfile.mkdtemp()) / "items.toml"
for name, some in {"five items": CONFIGURATIONS["permissions"], "a thousand items": CONFIGURATIONS["permissions"] * 200}.items():
    f.write_text(WRITE["Guidance and controls, by reader"](some)); t = []
    for _ in range(2000 if len(some) < 10 else 50): a = time.perf_counter(); items(f); t.append(time.perf_counter() - a)
    r[name] = {"items": len(some), "bytes": f.stat().st_size, "microseconds": round(statistics.median(t) * 1e6)}
pathlib.Path(sys.argv[1]).write_text(json.dumps(r, indent=1) + "\n"); print(r)
