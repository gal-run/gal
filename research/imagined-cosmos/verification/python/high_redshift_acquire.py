"""Acquire newly selected Sahyadri epochs and reduce to checksummed complex modes."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
from pathlib import Path
from urllib.request import urlopen

from sahyadri_acquire import ROOT, fetch_file
from sahyadri_fields import extract_haloes, particle_meshes
from sahyadri_modes import run as modes

GR = ("default2048", "var_Om_p2048")


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n")


def simulation_header(name, snap):
    u = (
        ROOT
        + f"data/sahyadri_sims/sims/sahyadri/{name}/r1/compressed/comp_snapshot_{snap:03d}_info.json"
    )
    with urlopen(u, timeout=35) as rsp:
        return rsp.read()


def choose_epochs(name, snaps, targets):
    with ThreadPoolExecutor(7) as pool:
        data = dict(zip(snaps, pool.map(lambda s: simulation_header(name, s), snaps)))
    lookup = {
        s: float(json.loads(header)["Header"]["Redshift"]) for s, header in data.items()
    }
    best = {min(snaps, key=lambda s: abs(lookup[s] - r)) for r in targets}
    return [(s, lookup[s], data[s]) for s in sorted(best, key=lookup.get)]


def calculate(raw, cache, reader, name, s, z, h, keep_raw):
    prefix = ROOT + "data/sahyadri_sims/"
    requests = [
        (
            s,
            "halos",
            prefix + f"halos/sahyadri/{name}/r1/compressed/out_{s}_basic.fits.gz",
        )
    ]
    requests.extend(
        (
            s,
            k,
            prefix
            + f"sims/sahyadri/{name}/r1/compressed/subsample1/comp_snapshot_{s:03d}_subsample1_{k}.h5",
        )
        for k in ("positions", "velocities")
    )
    cache.mkdir(parents=True, exist_ok=True)
    (cache / f"header-{s}.json").write_bytes(h)
    epoch = raw / f"{name}-{s}"
    epoch.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        provenance = list(pool.map(lambda p: fetch_file(p, epoch), requests))
    write(epoch / "epochs.json", {s: z})
    metadata = particle_meshes(epoch, s, z, reader)
    metadata["total_haloes"], metadata["selected_union"] = extract_haloes(epoch, s)
    modes(epoch)
    hashes = {}
    for path in epoch.glob("modes-*.npz"):
        dst = cache / path.name
        path.replace(dst)
        with dst.open("rb") as stream:
            hashes[dst.name] = file_digest(stream, "sha256").hexdigest()
    assert len(hashes) == 3
    write(
        cache / f"measurement-{s}.json",
        dict(metadata=metadata, inputs=provenance, mode_digests=hashes),
    )
    print("MEASURED", name, s, z, flush=True)
    # A successful compact replay preserves the measured modes. The caller can
    # preserve every raw public byte and large grid by passing --keep-raw.
    if not keep_raw:
        for item in epoch.iterdir():
            if item.name.startswith(
                ("comp_snapshot_", "out_", "field-", "haloes-", "epochs.")
            ):
                item.unlink()
        epoch.rmdir()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("analysis_folder", type=Path)
    p.add_argument("sahyadri_reader", type=Path)
    p.add_argument("--anchor", action="store_true")
    p.add_argument("--keep-raw", action="store_true")
    args = p.parse_args()
    if args.anchor:
        snaps, targets = range(35, 41), (1.35,)
    else:
        snaps, targets = range(27, 34), (1.7, 2.0)
    for name in GR:
        root = args.analysis_folder
        cache = (root / "anchor" if args.anchor else root) / name
        for s, z, h in choose_epochs(name, snaps, targets):
            if not (cache / f"measurement-{s}.json").is_file():
                calculate(
                    root / "bulk",
                    cache,
                    args.sahyadri_reader,
                    name,
                    s,
                    z,
                    h,
                    args.keep_raw,
                )


if __name__ == "__main__":
    main()
