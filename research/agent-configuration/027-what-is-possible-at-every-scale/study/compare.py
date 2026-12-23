#!/usr/bin/env python3
"""How many slips a comparison with the project shows: python3 study/compare.py data/compare.json     The rules are in AMENDMENT-2.md and AMENDMENT-3.md. No model."""
import collections, concurrent.futures as cf, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "025-which-file-holds-the-form/study"))
import slips, write
from files import CONFIGURATIONS, WRITE, read
from folder import fits_nothing

FORM = "Guidance and controls, by reader"; PLACES = {t for s in slips.STEPS for _, _, t, _ in s} | set(slips.WHERE); PROGRAMS = ("web-search", "format")
GROUPS = {"the eight": CONFIGURATIONS, "four others": {n: i for n, (_, i) in write.W.items()}}
def warned(items): return any(True for _ in fits_nothing(items, ("model", "sub", "person"), slips.DO, PLACES, PROGRAMS))


def one(job):
    group, name = job; text = WRITE[FORM](GROUPS[group][name]); items = read(FORM, text); assert not warned(items), name; before = slips.answers(items); seen = {}; n = collections.Counter(); missed = collections.Counter()
    for _, slip in slips.slips(text):
        o = slips.outcome(FORM, slip, items, before, seen)
        if not o.startswith(("words", "changed")): continue
        found = read(FORM, slip); w = warned(found); n[o, w] += 1
        if o == "words, looser" and not w: missed[next(json.dumps(b.get("on", b)) for a, b in zip(items, found) if a != b)] += 1
    return n, missed


if __name__ == "__main__":
    jobs = [(g, n) for g in GROUPS for n in GROUPS[g]]; result = {}
    with cf.ProcessPoolExecutor() as ex: parts = dict(zip(jobs, ex.map(one, jobs)))
    for g in GROUPS:
        n, missed = (sum((parts[j][k] for j in jobs if j[0] == g), collections.Counter()) for k in (0, 1))
        result[g] = {**{o: {"slips": n[o, True] + n[o, False], "warned": n[o, True]} for o in sorted({o for o, _ in n})}, "loosened and not warned": dict(missed.most_common())}
    pathlib.Path(sys.argv[1]).write_text(json.dumps(result, indent=1) + "\n"); print(json.dumps(result, indent=1))
