"""Lay out generated JSON so each numeric vector fits on a single reviewable line."""
from pathlib import Path
import hashlib
import json
import sys

DATA = Path(__file__).resolve().parents[1] / "data"


def pretty(value,depth=0):
    literal = json.dumps(value,sort_keys=True,allow_nan=False,separators=(",",":"))
    if len(literal) <= 184:
        return literal
    pad = "  "*depth
    if isinstance(value,list):
        left,right = "[","]"
        chunks = [pretty(x,depth+1) for x in value]
    elif isinstance(value,dict):
        left,right = "{","}"
        chunks = [json.dumps(k)+": "+pretty(value[k],depth+1) for k in sorted(value)]
    else:
        return literal
    sep = "\n"+pad+"  "
    return left+sep+(","+sep).join(chunks)+"\n"+pad+right


def render(p,export):
    before = p.read_text()
    data = json.loads(before)
    result = pretty(data)+"\n"
    canonical = lambda a:json.dumps(a,sort_keys=True,separators=(",",":")).encode()
    assert canonical(json.loads(result))==canonical(data)
    if export and result!=before:
        tmp = p.with_suffix(".layout")
        with tmp.open("x") as f:
            f.write(result)
        tmp.replace(p)
    assert p.read_text()==result
    print(p.name,hashlib.sha256(canonical(data)).hexdigest())


if __name__ == "__main__":
    for name in (("frozen",) if sys.argv[1:]==["--initial"] else ("frozen","path-lock")):
        render(DATA/(name+"-20261214.json"),sys.argv[1:] in (["--initial"],["--before-collection"]))
