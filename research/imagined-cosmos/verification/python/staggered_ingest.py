"""Acquire pinned FLAMINGO particle slices at complementary native-cell offsets."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
from importlib.metadata import version
import json
from pathlib import Path
from threading import local
import time

import numpy as np

from large_z2_ingest import CM_PER_MPC, PREFIX, SNAPSHOT, atomic_npz, factor, geometry, load, take


ALTERNATIVE = PREFIX + "/snapshots_downsampled/flamingo_0038.hdf5"
OFFSETS = np.array(((0,0,0),(0,0,1),(0,1,0),(1,0,1)))
WIDTH = 16
CACHED_WIDTH = 256
START_SEED = 685893
SUBCUBE_START = 16
BENCH_SEED = 9102842


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def as_json(path, data):
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")
    tmp.replace(path)


def lattice_id(ijk):
    return (ijk[:,0]*64 + ijk[:,1])*64 + ijk[:,2]


def source_layout(source):
    f = load(source)
    h, z, L, center, counts, offsets = geometry(f)
    ijk = np.floor(center*64/L).astype(np.int64)
    assert np.array_equal(np.sort(lattice_id(ijk)), np.arange(64**3))
    starts = offsets + np.random.default_rng(START_SEED).integers(0, counts-CACHED_WIDTH+1)
    return dict(h=h, redshift=z, L=L, center=center, ijk=ijk, starts=starts,
                rows=int(counts.sum()), offsets=offsets, counts=counts)


def split_at(ijk):
    return (~np.any((ijk[:,None,:] % 2 == OFFSETS[None,:,:]).all(axis=2),axis=1)).astype(np.int64)


class Reader:
    def __init__(self, source, plan):
        self.source = source
        self.plan = plan
        self.thread_files = local()

    def pair(self, ids, width=WIDTH):
        p = self.plan
        local_state = self.thread_files
        if not hasattr(local_state, "fields"):
            file = load(self.source)
            local_state.fields = file["PartType1/Coordinates"], file["PartType1/Velocities"]
        coord, vel = local_state.fields
        starts = p["starts"][ids]
        assert np.all(np.diff(starts) > 0)
        stamp = time.monotonic()
        x = take(coord, starts, width).reshape(len(ids),width,3)*factor(coord)*p["h"]/CM_PER_MPC
        midpoint = time.monotonic()
        v = take(vel, starts, width).reshape(x.shape)*factor(vel,True)/1e5
        end = time.monotonic()
        off = (x-p["center"][ids,None]+p["L"]/2)%p["L"]-p["L"]/2
        assert np.max(np.abs(off)) <= p["L"]/128+.001
        assert np.isfinite(x).all() and np.isfinite(v).all()
        return (x%p["L"]).astype("f4"), v.astype("f4"), (midpoint-stamp,end-midpoint)


def check_cache(directory, plan, selected):
    cache = {}
    wanted = np.zeros(64**3, dtype=bool)
    wanted[selected] = True
    with np.load(directory/"matter-plan.npz", allow_pickle=False) as old:
        np.testing.assert_allclose(old["box"], plan["L"], atol=1e-8, rtol=0)
        np.testing.assert_array_equal(old["start"], plan["starts"])
        np.testing.assert_allclose(old["cells"], plan["center"], atol=1e-8, rtol=0)
    for receipt in sorted(directory.glob("matter-[0-9][0-9].json")):
        for row in json.loads(receipt.read_text())["files"]:
            path = directory/row["file"]
            with np.load(path, allow_pickle=False) as source:
                ids = source["cell_id"]
                good = wanted[ids]
                if not np.any(good):
                    continue
                assert sha(path) == row["sha256"]
                use = ids[good]
                np.testing.assert_array_equal(source["start"][good], plan["starts"][use])
                for i,x,v in zip(use,source["positions"][good],source["velocities"][good]):
                    assert int(i) not in cache
                    cache[int(i)] = (x[:WIDTH].copy(),v[:WIDTH].copy())
    return cache


def timing_panel_cells(p, cells):
    # One cell in each of deterministically drawn coarse spatial regions.
    rng = np.random.default_rng(BENCH_SEED)
    key = lattice_id(p["ijk"]//4)
    order = np.argsort(key,kind="stable").reshape(4096,64)
    rows = rng.permutation(len(order))[:cells]
    chosen = order[rows,rng.integers(0,64,size=cells)]
    return chosen


def bench(out, source, plan, native, group):
    ids = np.argsort(lattice_id(plan["ijk"]))[lattice_id(native)]
    np.testing.assert_array_equal(plan["ijk"][ids],native)
    ids = ids[np.argsort(plan["starts"][ids])]
    reader = Reader(source,plan)
    stamp = time.monotonic()
    rows = []
    for part in np.array_split(ids, (len(ids)+group-1)//group):
        x,v,t = reader.pair(part)
        p=(x-plan["center"][part,None]+plan["L"]/2)%plan["L"]-plan["L"]/2
        radius=np.linalg.norm(p-p.mean(axis=1,keepdims=True),axis=2).max(axis=1)
        rms=np.sqrt(np.mean((v-v.mean(axis=1,keepdims=True))**2,axis=(1,2)))
        rows.append(dict(native_indices=plan["ijk"][part].tolist(),start=plan["starts"][part].tolist(),
                         seconds_coordinates=t[0],seconds_velocity=t[1],
                         radius_hmpc=radius.tolist(),velocity_rms_kms=rms.tolist()))
        print("TIMING_BLOCK", source.split("/")[-2], len(part), round(t[0],2), round(t[1],2), flush=True)
    duration=time.monotonic()-stamp
    report=dict(source=source, box_hmpc=plan["L"],redshift=plan["redshift"],archive_dm_rows=plan["rows"],
                reader_version=version("hdfstream"),site_count=len(ids),particle_rows=len(ids)*WIDTH,
                group_size=group, wall_seconds=duration, blocks=rows)
    as_json(out,report)
    print("TIMING_RESULT",out.name,len(ids),round(duration,3),flush=True)


def get_cube(folder, cache_dir, size, workers, batch, source=SNAPSHOT):
    plan = source_layout(source)
    origin = SUBCUBE_START if size == 16 else 0
    xyz = plan["ijk"]
    ids = np.flatnonzero(np.all((xyz>=origin)&(xyz<origin+size),axis=1))
    ids = ids[np.argsort(plan["starts"][ids])]
    assert len(ids)==size**3
    assert np.array_equal(np.bincount(split_at(xyz[ids])), [size**3//2]*2)
    folder.mkdir(parents=True,exist_ok=True)
    frozen = folder/"selection.npz"
    if not frozen.exists():
        atomic_npz(frozen, ids=ids, native_indices=xyz[ids], starts=plan["starts"][ids])
    else:
        with np.load(frozen, allow_pickle=False) as f:
            np.testing.assert_array_equal(f["ids"], ids)
            np.testing.assert_array_equal(f["starts"], plan["starts"][ids])
    cached = check_cache(cache_dir,plan,ids) if source == SNAPSHOT else {}
    reader = Reader(source,plan)
    stamp = time.monotonic()
    chunks = np.array_split(ids, (len(ids)+batch-1)//batch)
    def acquire(job):
        number, block = job
        dest = folder/f"sites-{number:04d}.npz"
        marker = folder/f"sites-{number:04d}.json"
        if dest.exists() and marker.is_file() and sha(dest)==json.loads(marker.read_text())["sha256"]:
            return json.loads(marker.read_text())
        from_cache = np.array([int(i) in cached for i in block])
        x = np.empty((len(block),WIDTH,3), dtype="f4")
        v = np.empty_like(x)
        for j in np.flatnonzero(from_cache):
            x[j],v[j]=cached[int(block[j])]
        timing=(0.,0.)
        if not np.all(from_cache):
            for attempt in range(3):
                try:
                    x[~from_cache],v[~from_cache],timing=reader.pair(block[~from_cache])
                    break
                except (OSError,ValueError,RuntimeError) as e:
                    if attempt==2:
                        raise
                    print("READ_RETRY",number,attempt,type(e).__name__,flush=True)
                    time.sleep(2**attempt)
        assert np.isfinite(x).all() and np.isfinite(v).all()
        atomic_npz(dest, ids=block, native_indices=xyz[block], starts=plan["starts"][block],
                   center=plan["center"][block], positions=x, velocities=v, cached=from_cache)
        row=dict(file=dest.name, sha256=sha(dest), sites=len(block), reused_sites=int(from_cache.sum()),
                 seconds_coordinates=timing[0], seconds_velocity=timing[1])
        as_json(marker,row)
        print("CUBE_BANK",size,number,len(block),int(from_cache.sum()),round(time.monotonic()-stamp,1),flush=True)
        return row
    with ThreadPoolExecutor(workers) as pool:
        receipts=list(pool.map(acquire,enumerate(chunks)))
    record=dict(source=source, redshift=plan["redshift"], full_box_hmpc=plan["L"],
              cube_from_native_index=origin,cube_native_cells_per_side=size,site_count=len(ids),
              particles_per_site=WIDTH,sites_per_split=(size**3)//2,selected_sha256=sha(frozen),
              reused_sites=sum(row["reused_sites"] for row in receipts),reader_version=version("hdfstream"),
              wall_seconds=time.monotonic()-stamp, files=receipts)
    as_json(folder/"receipt.json",record)
    print("CUBE_RECEIPT",size,record["site_count"],record["reused_sites"],round(record["wall_seconds"],1), flush=True)


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    sp = arg.add_subparsers(dest="command",required=True)
    a = sp.add_parser("cube")
    a.add_argument("folder",type=Path);a.add_argument("cache",type=Path)
    a.add_argument("--size",type=int,choices=(16,64),default=16)
    a.add_argument("--archive",choices=("full","downsample"),default="full")
    a.add_argument("--workers",type=int,default=4);a.add_argument("--batch",type=int,default=128)
    b = sp.add_parser("bench")
    b.add_argument("output",type=Path);b.add_argument("--archive",choices=("full","downsample"),default="full")
    b.add_argument("--sites",type=int,default=256);b.add_argument("--batch",type=int,default=256)
    o=arg.parse_args()
    if o.command=="cube":
        source=SNAPSHOT if o.archive=="full" else ALTERNATIVE
        get_cube(o.folder,o.cache,o.size,o.workers,o.batch,source)
    else:
        full=source_layout(SNAPSHOT)
        source=SNAPSHOT if o.archive=="full" else ALTERNATIVE
        other=full if source==SNAPSHOT else source_layout(source)
        ids=timing_panel_cells(full,o.sites)
        bench(o.output,source,other,full["ijk"][ids],o.batch)
