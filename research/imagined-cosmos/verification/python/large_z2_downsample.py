"""Compare released 1% particle blocks with full-snapshot reads at the same spatial sites."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import version
import json
from pathlib import Path
import time

import numpy as np

from large_z2_ingest import PREFIX, factor, geometry, load, take, CM_PER_MPC

SOURCE=PREFIX+"/snapshots_downsampled/flamingo_0038.hdf5"

def run(folder,out):
    data=load(SOURCE)
    h,z,L,cells,count,offset=geometry(data)
    with np.load(folder/"matter-plan.npz",allow_pickle=False) as plan:
        old=plan["cell_map"][0]
        centers=plan["cells"]
    # Select a deterministic spatially distributed panel of occupied native cells.
    # We repeat the measured full snapshot comparison at these exact cells.
    ids=old[np.random.default_rng(200604).choice(len(old),256,replace=False)]
    baseline={}
    for name in sorted(folder.glob("matter-00-*.npz")):
        with np.load(name,allow_pickle=False) as f:
            select=np.flatnonzero(np.isin(f["cell_id"],ids))
            for j in select:
                k=int(f["cell_id"][j])
                p=f["positions"][j]
                p=(p-centers[k]+L/2)%L-L/2
                baseline[k]=float(np.max(np.linalg.norm(p-p.mean(0),axis=1)))
    assert len(baseline)==len(ids)
    def index(x):
        xyz=np.floor(x/L*64).astype(np.int64)
        return (xyz[:,0]*64+xyz[:,1])*64+xyz[:,2]
    order=np.argsort(index(cells))
    lookup=order[index(centers[ids])]
    np.testing.assert_allclose(cells[lookup],centers[ids],atol=1e-6,rtol=0)
    rng=np.random.default_rng(904316)
    # Source product randomized at creation. These contiguous output blocks can
    # remain local, which is the effect this direct comparison measures.
    starts=offset[lookup]+rng.integers(0,count[lookup]-256+1)
    order=np.argsort(starts)
    start=time.monotonic()
    def read(job):
        i,ii=job
        local=load(SOURCE)
        coords=local["PartType1/Coordinates"]
        velocities=local["PartType1/Velocities"]
        x=take(coords,starts[ii],256).reshape(len(ii),256,3)*(factor(coords)/CM_PER_MPC*h)
        v=take(velocities,starts[ii],256).reshape(x.shape)*(factor(velocities,True)/1e5)
        p=(x-cells[lookup[ii],None,:]+L/2)%L-L/2
        assert np.max(abs(p))<L/128+.001
        radius=np.max(np.linalg.norm(p-p.mean(axis=1,keepdims=True),axis=-1),axis=1)
        dispersion=np.sqrt(np.mean((v-v.mean(axis=1,keepdims=True))**2,axis=(1,2)))
        print("DOWNSAMPLE_SCATTER",i,len(ii),round(time.monotonic()-start,1),flush=True)
        return ii,radius,dispersion
    with ThreadPoolExecutor(3) as pool:
        chunks=list(pool.map(read,enumerate(np.split(order,4))))
    radius=np.zeros(len(ids));disp=np.zeros(len(ids))
    for i,j,k in chunks:
        radius[i]=j;disp[i]=k
    elapsed=time.monotonic()-start
    compare=np.array([baseline[int(k)] for k in ids])
    q=dict(source=SOURCE,redshift=z,box_hmpc=L,sites=len(ids),rows_per_site=256,
        published_row_count=int(count.sum()),reader_version=version("hdfstream"),
        median_full_snapshot_radius_hmpc=float(np.median(compare)),
        median_downsample_snapshot_radius_hmpc=float(np.median(radius)),
        radius_ratio_quantiles=np.percentile(radius/compare,[5,50,95]).tolist(),
        median_downsample_within_site_velocity_rms_kms=float(np.median(disp)),
        paired_native_cell_ids=ids.tolist(),row_starts=starts.tolist(),
        full_radius_hmpc=compare.tolist(),downsample_radius_hmpc=radius.tolist(),
        timed_scattered_read_seconds=elapsed)
    (out/"downsample-scattered.json").write_text(json.dumps(q,indent=2)+"\n")
    print("DOWNSAMPLE_SCATTERED_RESULT", {k:v for k,v in q.items() if not isinstance(v,list)},flush=True)
    return q

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("data",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args();run(a.data,a.out)
