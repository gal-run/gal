"""Retrieve the complete versioned Planck SMICA FITS using validated HTTP ranges."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import sys
import time
from urllib.request import Request, urlopen

URL = "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/maps/component-maps/cmb/COM_CMB_IQU-smica_2048_R3.00_full.fits"


def fetch(output):
    scratch = output.parent / (output.name + ".parts")
    scratch.mkdir(parents=True, exist_ok=True)
    with urlopen(Request(URL, headers={"Range": "bytes=0-79"}), timeout=45) as r:
        size = int(r.headers["Content-Range"].split("/")[-1])
    step = 8 * 1024 * 1024

    def part(i):
        lo = i * step
        hi = min(lo + step, size) - 1
        dest = scratch / f"{i:04}.part"
        if dest.exists() and dest.stat().st_size == hi - lo + 1:
            return dest
        for attempt in range(4):
            try:
                with urlopen(
                    Request(URL, headers={"Range": f"bytes={lo}-{hi}"}), timeout=80
                ) as r:
                    if r.headers.get("Content-Range") != f"bytes {lo}-{hi}/{size}":
                        raise ValueError(r.headers.get("Content-Range"))
                    b = r.read()
                if len(b) != hi - lo + 1:
                    raise IOError("Truncated response")
                dest.write_bytes(b)
                return dest
            except (OSError, ValueError):
                if attempt == 3:
                    raise
                time.sleep(2**attempt)

    count = (size + step - 1) // step
    tmp = output.with_suffix(".partial")
    digest = hashlib.sha256()
    with ThreadPoolExecutor(max_workers=8) as pool, tmp.open("wb") as f:
        for item in pool.map(part, range(count)):
            data = item.read_bytes()
            f.write(data)
            digest.update(data)
    if tmp.stat().st_size != size:
        raise IOError("Incorrect FITS size")
    if (
        digest.hexdigest()
        != "60952c645eb33d151905ddf5837477e15ca02a3261feca4ceca3c3feece4f9ac"
    ):
        raise ValueError("Planck PR3 product hash differs")
    tmp.replace(output)
    print("SMICA", size, digest.hexdigest(), flush=True)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
