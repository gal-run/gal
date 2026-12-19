"""Read spatially balanced matter and halo velocity samples from the public FLAMINGO release."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
from importlib.metadata import version
import json
from pathlib import Path
from threading import local
import time

import hdfstream
import numpy as np

SERVER="https://dataweb.cosma.dur.ac.uk:8443/hdfstream"
PREFIX="FLAMINGO/L2p8_m9/L2p8_m9_DMO"
SNAPSHOT=PREFIX+"/snapshots/flamingo_0038/flamingo_0038.hdf5"
CATALOGUE=PREFIX+"/SOAP-HBT/halo_properties_0038.hdf5"
CM_PER_MPC=3.0856775814913673e24
GRAMS_PER_SOLAR_MASS=1.988409870698051e33
MATTER_BLOCK=256
HALO_STRATA=256
HALO_ROWS=24576
RANGES_PER_REQUEST=128

def load(name):
    return hdfstream.open(SERVER,name,max_depth=1,data_size_limit=0)

def scalar(x):
    return float(np.ravel(x)[0])

def factor(data,physical=False):
    typ="physical CGS (including cosmological corrections)" if physical else "CGS (not including cosmological corrections)"
    return scalar(data.attrs["Conversion factor to "+typ])

def atomic_npz(dest,**objects):
    temp=dest.with_suffix(".tmp")
    with temp.open("wb") as file:
        np.savez_compressed(file,**objects)
    temp.replace(dest)

def digest(dest):
    with dest.open("rb") as file:
        return file_digest(file,"sha256").hexdigest()

def geometry(file):
    h=scalar(file["Cosmology"].attrs["h"])
    z=scalar(file["Header"].attrs["Redshift"])
    x=file["PartType1/Coordinates"]
    L=scalar(file["Header"].attrs["BoxSize"])*factor(x)/CM_PER_MPC*h
    assert abs(z-2.)<1e-12 and abs(L-1906.8)<1e-3
    centers=file["Cells/Centres"][...]*factor(x)/CM_PER_MPC*h
    counts=file["Cells/Counts/PartType1"][...]
    offsets=file["Cells/OffsetsInFile/PartType1"][...]
    sort=np.argsort(offsets)
    assert len(counts)==len(centers)==64**3 and counts.sum()==x.shape[0] and counts.min()>MATTER_BLOCK
    np.testing.assert_array_equal(offsets[sort][1:]-offsets[sort][:-1],counts[sort][:-1])
    return h,z,L,centers,counts,offsets

def layout(cell,L):
    ijk=(cell*64/L).astype(int)
    assert ijk.min()==0 and ijk.max()==63 and len(np.unique(ijk,axis=0))==64**3
    # Nested round pairs. Both splits cover each of 16^3 macro cells at every added round.
    key=(ijk[:,0]//4)*16**2+(ijk[:,1]//4)*16+ijk[:,2]//4
    native_order=np.argsort(key,kind="stable").reshape(-1,64)
    rng=np.random.default_rng(881704)
    return rng.permuted(native_order,axis=1).T

def write_plan(folder,rounds):
    f=load(SNAPSHOT)
    h,z,L,cell,count,offset=geometry(f)
    order=layout(cell,L)
    rng=np.random.default_rng(685893)
    begins=offset+rng.integers(0,count-MATTER_BLOCK+1)
    rows=[]
    for j in range(rounds*2):
        subset=order[j]
        ord_indices=np.argsort(begins[subset],kind="stable")
        rows.append(subset[ord_indices])
    np.savez_compressed(folder/"matter-plan.npz",h=h,redshift=z,box=L,cells=cell,
                        start=begins,counts=count,cell_map=rows)
    return h,z,L,cell,begins,rows

def take(field,start,width):
    extra=(slice(None),)*(len(field.shape)-1)
    return field.request_slices([(slice(int(x),int(x)+width),*extra) for x in start])

def matter(folder,rounds,workers):
    h,z,L,cells,starts,rows=write_plan(folder,rounds)
    process=local()
    def retrieve(piece):
        r,i,idx=piece
        dst=folder/f"matter-{r:02d}-{i:03d}.npz"
        if dst.exists():
            return
        for attempt in range(4):
            try:
                if not hasattr(process,"fields"):
                    f=load(SNAPSHOT)
                    process.fields=f["PartType1/Coordinates"],f["PartType1/Velocities"]
                x,v=process.fields
                a=take(x,starts[idx],MATTER_BLOCK)*(factor(x)/CM_PER_MPC*h)
                b=take(v,starts[idx],MATTER_BLOCK)*(factor(v,True)/1e5)
                a=(a%L).reshape(len(idx),MATTER_BLOCK,3)
                b=b.reshape(a.shape)
                distance=(a-cells[idx,None,:]+L/2)%L-L/2
                assert np.max(abs(distance))<=L/128+.001
                assert np.isfinite(b).all()
                atomic_npz(dst,positions=a.astype("f4"),velocities=b.astype("f4"),cell_id=idx,start=starts[idx])
                return
            except (OSError,ValueError,RuntimeError) as error:
                if attempt==3:
                    raise
                print("RETRY",r,i,attempt,type(error).__name__,str(error)[:90],flush=True)
                time.sleep(2**attempt)
    started=time.monotonic()
    with ThreadPoolExecutor(workers) as pool:
        for r,row in enumerate(rows):
            groups=np.split(row,len(row)//RANGES_PER_REQUEST)
            list(pool.map(retrieve,((r,i,x) for i,x in enumerate(groups))))
            entries=[dict(file=file.name,sha256=digest(file),bytes=file.stat().st_size)
                     for file in sorted(folder.glob(f"matter-{r:02d}-*.npz"))]
            assert len(entries)==len(groups)
            receipt=dict(part=r,split=r%2,spatial_sites=len(row),read_particle_rows=len(row)*MATTER_BLOCK,
                         elapsed_seconds=time.monotonic()-started,files=entries)
            (folder/f"matter-{r:02d}.json").write_text(json.dumps(receipt,indent=2)+"\n")
            print("SPATIAL_PART",r,receipt["spatial_sites"],round(receipt["elapsed_seconds"],1),flush=True)

def halos(folder,workers,strata=HALO_STRATA,rows_per_stratum=HALO_ROWS):
    f=load(CATALOGUE)
    p=load(SNAPSHOT)
    h,z,L,*_=geometry(p)
    c=f["InputHalos/IsCentral"]
    total=c.shape[0]
    edges=np.linspace(0,total,strata+1,dtype=np.int64)
    rng=np.random.default_rng(7415132)
    starts=rng.integers(edges[:-1],edges[1:]-rows_per_stratum+1)
    local_control=local()
    def retrieve(groups):
        missing=[j for j in groups if not (folder/f"halo-{j:03d}.npz").exists()]
        if not missing:
            return
        for attempt in range(4):
            try:
                if not hasattr(local_control,"fields"):
                    source=load(CATALOGUE)
                    local_control.fields=[source[k] for k in ("InputHalos/IsCentral","SO/200_crit/TotalMass","BoundSubhalo/CentreOfMass","BoundSubhalo/CentreOfMassVelocity")]
                central,mass,xyz,vel=local_control.fields
                idx=starts[missing]
                n=len(idx)
                mm=np.asarray(take(mass,idx,rows_per_stratum),float).reshape(n,rows_per_stratum)*(factor(mass,True)/GRAMS_PER_SOLAR_MASS*h)
                qc=take(central,idx,rows_per_stratum).reshape(n,rows_per_stratum)
                px=take(xyz,idx,rows_per_stratum).reshape(n,rows_per_stratum,3)*(factor(xyz)/CM_PER_MPC*h)
                pv=take(vel,idx,rows_per_stratum).reshape(n,rows_per_stratum,3)*(factor(vel,True)/1e5)
                for k,j in enumerate(missing):
                    choose=(qc[k]==1)&(mm[k]>=5e11)&(mm[k]<2e12)
                    x=px[k,choose];v=pv[k,choose]
                    assert np.isfinite(x).all() and np.isfinite(v).all()
                    atomic_npz(folder/f"halo-{j:03d}.npz",positions=(x%L).astype("f4"),velocities=v.astype("f4"),
                               mass=mm[k,choose],index=idx[k]+np.flatnonzero(choose))
                print("HALO_BLOCKS",int(groups[0]),int(groups[-1]),flush=True)
                return
            except (OSError,ValueError,RuntimeError) as error:
                if attempt==3:
                    raise
                print("HALO_RETRY",int(groups[0]),attempt,type(error).__name__,str(error)[:95],flush=True)
                time.sleep(2**attempt)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(retrieve,np.split(np.arange(strata),HALO_STRATA//8)))
    files=[folder/f"halo-{j:03d}.npz" for j in range(len(starts))]
    manifest=dict(redshift=z,box_hmpc=L,h=h,source=CATALOGUE,total_catalogue_rows=total,
                  stratum_edges=edges.tolist(),starts=starts.tolist(),rows_per_stratum=rows_per_stratum,
                  selection="Random contiguous row block in each catalogue index stratum. The spatial distribution and dependence of sampled halo sites are audited by the reducer.",
                  files=[dict(file=p.name,bytes=p.stat().st_size,sha256=digest(p)) for p in files])
    (folder/"halo-receipt.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("HALO_RECEIPT",total,sum(p.stat().st_size for p in files),flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("product",choices=("matter","halo"))
    parser.add_argument("--rounds",type=int,default=4)
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--halo-strata",type=int,choices=(256,1024),default=HALO_STRATA)
    args=parser.parse_args()
    assert 1<=args.rounds<=16
    args.folder.mkdir(parents=True,exist_ok=True)
    if args.product=="halo":
        halos(args.folder,args.workers,args.halo_strata,HALO_ROWS*HALO_STRATA//args.halo_strata)
    else:
        matter(args.folder,args.rounds,args.workers)
