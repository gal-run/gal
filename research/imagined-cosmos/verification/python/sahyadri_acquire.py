"""Acquire immutable input bytes from the authors' release, with verified HTTP ranges and resumable chunks."""

import concurrent.futures as futures
import hashlib
import json
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen

ROOT = "https://sahyadri.tifr.res.in/"
COSMO = "default2048"
SIZE = 8 * 1024 * 1024
TARGETS = [0, 0.5, 1, 1.5, 2.3]


def read_range(url, start, end):
    for attempt in range(5):
        try:
            request = Request(
                url,
                headers={
                    "Range": f"bytes={start}-{end}",
                    "Accept-Encoding": "identity",
                },
            )
            with urlopen(request, timeout=75) as r:
                h = re.fullmatch(
                    r"bytes (\d+)-(\d+)/(\d+)", r.headers.get("Content-Range", "")
                )
                if r.status != 206 or not h or (int(h[1]), int(h[2])) != (start, end):
                    raise OSError(
                        f'Unexpected range {r.status} {r.headers.get("Content-Range")}'
                    )
                data = r.read(end - start + 2)
                if len(data) != end - start + 1:
                    raise OSError("Truncated range")
                return data, int(h[3])
        except (OSError, ValueError) as exc:
            if attempt == 4:
                raise
            time.sleep(1 + attempt)


def fetch_file(job, cache):
    snap, kind, url = job
    name = url.split("/")[-1]
    dest = cache / name
    manifest = cache / (name + ".json")
    if manifest.exists() and dest.is_file():
        record = json.loads(manifest.read_text())
        if dest.stat().st_size == record["bytes"]:
            return record
    _, total = read_range(url, 0, 31)
    parts = cache / (name + ".parts")
    parts.mkdir(exist_ok=True)

    def chunk(start):
        end = min(start + SIZE, total) - 1
        target = parts / str(start)
        if target.is_file() and target.stat().st_size == end - start + 1:
            return
        data, n = read_range(url, start, end)
        assert n == total
        tmp = target.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.replace(target)

    starts = list(range(0, total, SIZE))
    with futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(chunk, starts))
    digest = hashlib.sha256()
    with dest.with_suffix(".assembling").open("wb") as out:
        for start in starts:
            data = (parts / str(start)).read_bytes()
            digest.update(data)
            out.write(data)
    dest.with_suffix(".assembling").replace(dest)
    for start in starts:
        (parts / str(start)).unlink()
    parts.rmdir()
    record = dict(
        snapshot=snap, product=kind, url=url, bytes=total, sha256=digest.hexdigest()
    )
    manifest.write_text(json.dumps(record, indent=2) + "\n")
    print("STAGED", snap, kind, total, digest.hexdigest(), flush=True)
    return record


def main(cache):
    cache.mkdir(parents=True, exist_ok=True)
    scale_file = cache / "outputs100.txt"
    with urlopen(ROOT + "resources/outputs100.txt", timeout=25) as r:
        scale_file.write_bytes(r.read())
    scale = [
        float(line) for line in scale_file.read_text().splitlines() if line.strip()
    ]
    if len(scale) == 100 and scale[-1] < 1:
        scale.append(1.0)  # authors identify snapshot 100 as today's epoch
    assert len(scale) == 101 and scale[-1] == 1
    z = [1 / a - 1 for a in scale]
    snaps = [min(range(len(z)), key=lambda s: abs(z[s] - target)) for target in TARGETS]
    nominal = {s: z[s] for s in snaps}
    (cache / "scheduled-epochs.json").write_text(json.dumps(nominal, indent=2) + "\n")
    plan = {}
    for snap in snaps:
        url = (
            ROOT
            + f"data/sahyadri_sims/sims/sahyadri/{COSMO}/r1/compressed/comp_snapshot_{snap:03d}_info.json"
        )
        with urlopen(url, timeout=60) as response:
            raw = response.read()
        (cache / f"header-{snap}.json").write_bytes(raw)
        header = json.loads(raw)["Header"]
        actual = float(header["Redshift"])
        assert (
            abs(1 / float(header["Time"]) - 1 - actual) < 1e-12
            and header["BoxSize"] == 200.0
        )
        plan[snap] = actual
    (cache / "epochs.json").write_text(json.dumps(plan, indent=2) + "\n")
    print("EPOCHS", plan, flush=True)
    jobs = []
    for s in snaps:
        prefix = ROOT + "data/sahyadri_sims/"
        jobs.extend(
            [
                (
                    s,
                    "halos",
                    prefix
                    + f"halos/sahyadri/{COSMO}/r1/compressed/out_{s}_basic.fits.gz",
                )
            ]
            + [
                (
                    s,
                    key,
                    prefix
                    + f"sims/sahyadri/{COSMO}/r1/compressed/subsample1/comp_snapshot_{s:03d}_subsample1_{key}.h5",
                )
                for key in ["positions", "velocities"]
            ]
        )
    with futures.ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(lambda j: fetch_file(j, cache), jobs))
    (cache / "input-manifest.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        COSMO = sys.argv[2]
        if COSMO not in ("default2048", "var_w_p2048", "var_Om_p2048"):
            raise ValueError(COSMO)
    main(Path(sys.argv[1]))
