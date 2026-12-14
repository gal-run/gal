"""Optional reconstruction of exact public inputs and calibration. No client is launched."""
from concurrent.futures import ThreadPoolExecutor
import importlib.util
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("frame",Path(__file__).with_name("frame.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
T,F = B.T,B.F


def verify_archive(cache, workers):
    manifest = T.load(B.MANIFEST)
    rows = F.frame(cache)
    assert list(rows)==[r["task"] for r in manifest["rows"]]
    def tree(e):
        r = rows[e["task"]]
        F.archive(r,cache,e["archive_sha256"])
        T.R.P.build(r,cache,e["archive_sha256"])
        if "phase" in e:
            t = T.build(r,cache)
            assert e["start"]==F.sha(T.request(t,"start").encode())
            for stage,names in T.parts(r,e,cache).items():
                assert T.digest(names)==e["tests"][stage]["digest"]
        return e["task"]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for task in pool.map(tree,manifest["rows"]):
            print(task,flush=True)


def controls(cache, output):
    result = B.make(cache,output)
    counts = B.check(result)
    saved = T.load(B.MANIFEST)
    if result!=saved:
        for expected, observed in zip(saved["rows"],result["rows"],strict=True):
            if observed!=expected:
                print("mismatch",expected["task"],expected["reason"],observed["reason"],
                      sorted(k for k in set(expected)|set(observed) if expected.get(k)!=observed.get(k)))
        raise ValueError("screen changed")
    assert counts==T.load(T.DATA/"controls-20261214.json")
    print("identical frame",T.digest(saved))


if __name__=="__main__":
    if sys.argv[1]=="sources":
        verify_archive(Path(sys.argv[2]).resolve(),int(sys.argv[3]))
    elif sys.argv[1]=="verify":
        controls(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    else:
        raise SystemExit("expected sources CACHE WORKERS or verify CACHE SCREEN")
