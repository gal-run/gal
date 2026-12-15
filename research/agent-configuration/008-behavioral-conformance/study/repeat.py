"""Opt-in replay with a separate lab. No inference and no remote connection in any observer."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]/"009-configuration-equivalence"/"study"))
import collect as C
import reduce as R
import physical as P


def repeat(a):
    assert __debug__
    a.out.mkdir(exist_ok=True, parents=True)
    base = a.out/"discovery"
    renamed = a.out/"renamings"
    def run(*argv):
        return subprocess.run([sys.executable, "-IB", *map(str, argv)], check=True)
    for m in C.ROLES:
        for i in (0, 1):
            run(HERE/"collect.py", m, i, a.lab, base, "--workers", a.workers, "--batch", "96",
                "--new", a.new, "--old", a.old)
    fresh = list(R.pack(base))
    assert fresh == list(map(json.loads, R.PRIMARY.read_text().splitlines()))
    edge = subprocess.check_output([sys.executable, "-IB", str(HERE/"edges.py"), a.lab, a.new], text=True)
    assert json.loads(edge) == json.loads((R.DATA/"boundaries-20261215.json").read_text())
    print("All discovery and policy rows, both orders and boundary checks matched.", flush=True)
    for m in C.L.MODES:
        run(Path(P.__file__), "observe", m, a.lab, renamed, "--workers", a.workers, "--new", a.new)
    materialized = [r for path in sorted(renamed.glob("*.json")) for r in json.loads(path.read_text())]
    assert materialized == list(map(json.loads, P.RESULT.read_text().splitlines()))
    print("Matched", len(materialized), "materialized renamed layouts.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("lab", "out", "new", "old"):
        p.add_argument(name, type=lambda x: Path(x).resolve())
    p.add_argument("--workers", type=int, default=4)
    repeat(p.parse_args())
