"""Rebuild the exact task frame, or compare fresh calibration results to the published ones."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import receipts as R
D, C = R.D, R.E.C


def build(cache, workers):
    data = C.F.frame(cache)
    manifest, _ = R.design()
    def one(entry):
        row = entry[0]
        source = data[row["task"]]
        assert source["base_commit"] == row["base_commit"]
        C.F.archive(source, cache, row["archive_sha256"])
        return D.build(*entry, cache, C)[0]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i, (rebuilt, frozen) in enumerate(zip(pool.map(one, D.ordered()), manifest["rows"], strict=True)):
            assert rebuilt == frozen
            print(i+1, "inputs verified", flush=True)


def check(folder, controls=R.CONTROLS):
    manifest, _ = R.design()
    for source, s in zip(R.read(controls), manifest["rows"], strict=True):
        observed = R.record(folder, s, "controls")["checks"]
        assert source["task"] == s["task"] and R.qualify(observed, s)
        for mode, x in observed.items():
            assert {k: v for k, v in x.items() if k != "seconds"} == {
                k: v for k, v in source["qualified"][mode].items() if k != "seconds"}
    print("Matched all base and reference controls, including individual case outcomes.")


if __name__ == "__main__":
    assert __debug__
    if sys.argv[1] == "build":
        build(Path(sys.argv[2]).resolve(), int(sys.argv[3]))
    elif sys.argv[1] == "check":
        check(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve() if len(sys.argv) == 4 else R.CONTROLS)
    else:
        raise SystemExit("expected build or check")
