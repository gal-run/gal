"""Read stratified particle slices and selected halo fields from the public COSMA API."""

import argparse
import concurrent.futures
from hashlib import file_digest
from importlib.metadata import version
import json
from pathlib import Path
import sys
import time
from threading import local

import hdfstream
import numpy as np

SERVER = "https://dataweb.cosma.dur.ac.uk:8443/hdfstream"
SNAPS = (37, 43, 48, 32)
RUNS = ("L1_m9_DMO", "L1_m9")
CM_PER_MPC = 3.0856775814913673e24
GRAMS_PER_SOLAR_MASS = 1.988409870698051e33
BLOCKS = 4096
WIDTH = 1024


def json_value(x):
    return np.asarray(x).tolist()


def factor(dataset, scale, units):
    attrs = dataset.attrs
    key = (
        "Conversion factor to physical CGS (including cosmological corrections)"
        if units == "physical"
        else "Conversion factor to CGS (not including cosmological corrections)"
    )
    return float(np.ravel(attrs[key])[0])


def save(path, **arrays):
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as t:
        np.savez_compressed(t, **arrays)
    tmp.replace(path)
    with path.open("rb") as src:
        return file_digest(src, "sha256").hexdigest()


def source(run, snap):
    root = hdfstream.open(SERVER, "/")
    prefix = f"FLAMINGO/L1_m9/{run}/"
    filename = f"flamingo_{snap:04d}"
    snap_path = prefix + f"snapshots/{filename}/{filename}.hdf5"
    halo_path = prefix + f"SOAP-HBT/halo_properties_{snap:04d}.hdf5"
    return root[snap_path], root[halo_path], snap_path, halo_path


def halos(file, a, h):
    central = file["InputHalos/IsCentral"]
    mass = file["SO/200_crit/TotalMass"]
    bound_mass = file["BoundSubhalo/TotalMass"]
    number = file["SO/200_crit/NumberOfDarkMatterParticles"]
    loc = file["BoundSubhalo/CentreOfMass"]
    vel = file["BoundSubhalo/CentreOfMassVelocity"]
    # Equal catalogue row ranges keep halo properties aligned across responses.
    selected = []
    for i in range(0, central.shape[0], 750_000):
        stop = min(i + 750_000, central.shape[0])
        is_central = np.asarray(central[i:stop]).reshape(-1) == 1
        masses = np.asarray(mass[i:stop], dtype=float).reshape(-1) * (
            factor(mass, a, "physical") / GRAMS_PER_SOLAR_MASS * h
        )
        take = is_central & (masses >= 5e11) & (masses < 2e12)
        if not take.any():
            continue
        px = np.asarray(loc[i:stop][take], dtype=float) * (
            factor(loc, a, "comoving") / CM_PER_MPC * h
        )
        pv = vel[i:stop][take] * factor(vel, a, "physical") / 1e5
        pn = number[i:stop][take]
        mb = np.asarray(bound_mass[i:stop][take], dtype=float) * (
            factor(bound_mass, a, "physical") / GRAMS_PER_SOLAR_MASS * h
        )
        selected.append(np.column_stack([px, pv, masses[take], pn, mb]))
    rows = np.vstack(selected)
    assert 50 < len(rows) < 5_000_000 and np.isfinite(rows).all()
    return rows, central.shape[0]


def plan(total, seed):
    # One equal-size random block per index stratum. Index strata cover the
    # complete periodic volume even when the file is sorted spatially.
    rng = np.random.default_rng(seed)
    edges = np.linspace(0, total, BLOCKS + 1, dtype=np.int64)
    assert min(np.diff(edges)) > WIDTH
    return rng.integers(edges[:-1], edges[1:] - WIDTH + 1)


def transfer(folder, run, snap):
    field, cat, snap_path, halo_path = source(run, snap)
    coords = field["PartType1/Coordinates"]
    vel = field["PartType1/Velocities"]
    header = field["Header"].attrs
    redshift = float(np.ravel(header["Redshift"])[0])
    a = 1 / (1 + redshift)
    cosm = field["Cosmology"].attrs
    h = float(np.ravel(cosm["h"])[0])
    L = (
        float(np.ravel(header["BoxSize"])[0])
        * factor(coords, a, "comoving")
        / CM_PER_MPC
        * h
    )
    assert 600 < L < 750 and coords.shape == vel.shape
    zcat = float(np.ravel(cat["Header"].attrs["Redshift"])[0])
    np.testing.assert_allclose(zcat, redshift, rtol=0, atol=2e-9)
    halo_path_local = folder / f"{run}-{snap}-haloes.npz"
    halo_info = folder / f"{run}-{snap}-halo.json"

    def download_haloes():
        if halo_info.is_file():
            return
        tracer, all_count = halos(cat, a, h)
        digest = save(halo_path_local, tracer=tracer)
        halo_info.write_text(
            json.dumps(dict(rows=all_count, selected=len(tracer), sha256=digest))
        )
        print("HALOS", run, snap, all_count, len(tracer), flush=True)

    chunks = folder / f"{run}-{snap}-chunks"
    chunks.mkdir(exist_ok=True)
    starts = plan(coords.shape[0], 184011 + snap)
    groups = np.split(starts, BLOCKS // 128)
    sessions = local()

    def download(job):
        i, rows = job
        dest = chunks / f"part-{i:03d}.npz"
        if dest.is_file():
            return
        for try_number in range(4):
            try:
                # One HTTP session per request worker.
                if not hasattr(sessions, "datasets"):
                    f = hdfstream.open(SERVER, "/")[snap_path]
                    sessions.datasets = (
                        f["PartType1/Coordinates"],
                        f["PartType1/Velocities"],
                    )
                c, v = sessions.datasets
                selection = [(slice(int(s), int(s + WIDTH)), slice(None)) for s in rows]
                px = (
                    c.request_slices(selection)
                    * factor(c, a, "comoving")
                    / CM_PER_MPC
                    * h
                )
                pv = v.request_slices(selection) * (factor(v, a, "physical") / 1e5)
                assert (
                    px.shape == pv.shape == (len(rows) * WIDTH, 3)
                    and np.isfinite(px).all()
                    and np.isfinite(pv).all()
                )
                assert px.min() > -0.01 and px.max() < L + 0.01
                with dest.with_suffix(".tmp").open("wb") as stream:
                    np.savez(
                        stream, x=(px % L).astype("f4"), v=pv.astype("f4"), start=rows
                    )
                dest.with_suffix(".tmp").replace(dest)
                if i % 8 == 0:
                    print("PARTICLES", run, snap, i, len(groups), flush=True)
                return
            except (ValueError, OSError, RuntimeError) as err:
                print(
                    "RETRY",
                    run,
                    snap,
                    i,
                    try_number,
                    type(err).__name__,
                    str(err)[:140],
                    flush=True,
                )
                if try_number == 3:
                    raise
                time.sleep(2**try_number)

    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        futures = [pool.submit(download_haloes)]
        futures.extend(pool.submit(download, i) for i in enumerate(groups))
        for f in concurrent.futures.as_completed(futures):
            f.result()
    hashes = []
    for i in range(len(groups)):
        with (chunks / f"part-{i:03d}.npz").open("rb") as src:
            hashes.append(file_digest(src, "sha256").hexdigest())
    receipt = dict(
        run=run,
        snapshot=snap,
        redshift=redshift,
        box_hmpc=L,
        h=h,
        coordinates_factor=factor(coords, a, "comoving") / CM_PER_MPC * h,
        velocity_factor=factor(vel, a, "physical") / 1e5,
        total_native_particle_rows=coords.shape[0],
        particle_rows=BLOCKS * WIDTH,
        sampling_seed=184011 + snap,
        blocks=BLOCKS,
        particles_per_block=WIDTH,
        package=version("hdfstream"),
        endpoint=SERVER,
        particle_path=snap_path,
        halo_path=halo_path,
        catalogue=json.loads(halo_info.read_text()),
        particle_bundle_hashes=hashes,
    )
    (folder / f"{run}-{snap}-acquisition.json").write_text(
        json.dumps(receipt, indent=2) + "\n"
    )
    print(
        "FLAMINGO_ACQUIRED", run, snap, redshift, receipt["particle_rows"], flush=True
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("run", choices=RUNS)
    p.add_argument("snapshot", type=int, nargs="+", choices=SNAPS)
    a = p.parse_args()
    a.folder.mkdir(parents=True, exist_ok=True)
    for snap in a.snapshot:
        transfer(a.folder, a.run, snap)
