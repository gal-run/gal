"""Read the independently phased FLAMINGO L1 particle apertures and SOAP window."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
from pathlib import Path
from threading import local
from time import monotonic, sleep

import numpy as np

from large_z2_ingest import (CM_PER_MPC, GRAMS_PER_SOLAR_MASS, atomic_npz, factor, load, scalar, take)
from staggered_ingest import split_at


PREFIX="FLAMINGO/L1_m9/L1_m9_DMO"
SNAPSHOT=PREFIX+"/snapshots/flamingo_0037/flamingo_0037.hdf5"
CATALOGUE=PREFIX+"/SOAP-HBT/halo_properties_0037.hdf5"
NATIVE=32
ORIGIN=4
SIDE=22
WIDTH=16
SEED=685893


def sha(path):
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def write(path,doc):
    tmp=path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
    tmp.replace(path)


def geometry():
    s=load(SNAPSHOT)
    p=s["PartType1/Coordinates"]
    z=scalar(s["Header"].attrs["Redshift"])
    assert abs(z-2.)<1e-10
    h=scalar(s["Cosmology"].attrs["h"])
    norm=factor(p)*h/CM_PER_MPC
    L=scalar(s["Header"].attrs["BoxSize"])*norm
    assert abs(L-681.)<1e-5
    cell=np.asarray(s["Cells/Centres"][:])*norm
    count=np.asarray(s["Cells/Counts/PartType1"][:])
    starts=np.asarray(s["Cells/OffsetsInFile/PartType1"][:])
    assert len(count)==NATIVE**3 and count.sum()==p.shape[0]
    order=np.argsort(starts)
    np.testing.assert_array_equal(np.diff(starts[order]),count[order[:-1]])
    ijk=np.floor(cell*NATIVE/L).astype(np.int64)
    assert len(np.unique(ijk,axis=0))==NATIVE**3
    np.testing.assert_allclose(cell,(ijk+.5)*L/NATIVE,atol=2e-6,rtol=0)
    return z,h,L,ijk,starts,count


def process_threads(parts,read,workers):
    def retry(x):
        for attempt in range(4):
            try:
                return read(x)
            except (OSError,RuntimeError,ValueError) as err:
                if attempt==3:
                    raise
                print("SOURCE_RETRY",x[0],attempt,type(err).__name__,flush=True)
                sleep(2**attempt)
    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(retry,parts))


def resume(target,receipt):
    if not target.exists() or not receipt.exists():
        return None
    accepted=json.loads(receipt.read_text())
    assert sha(target)==accepted["sha256"]
    return accepted


def matter(folder,workers):
    z,h,L,ijk,starts,count=geometry()
    selected=np.flatnonzero(np.all((ijk>=ORIGIN)&(ijk<ORIGIN+SIDE),axis=1))
    assert len(selected)==SIDE**3
    start=starts+np.random.default_rng(SEED).integers(0,count-WIDTH+1)
    ordered=selected[np.argsort(start[selected],kind="stable")]
    first=split_at(ijk[ordered])==0
    assert np.count_nonzero(first)==len(first)//2
    plan=folder/"matter-plan.npz"
    atomic_npz(plan,indices=ordered,native_ijk=ijk[ordered],starts=start[ordered],first=first)
    session=local()
    t=monotonic()
    def one(job):
        j,ids=job
        target=folder/f"matter-{j:03d}.npz"
        receipt=target.with_suffix(".json")
        old=resume(target,receipt)
        if old is not None:
            return old
        if not hasattr(session,"sources"):
            s=load(SNAPSHOT)
            session.sources=(s["PartType1/Coordinates"],s["PartType1/Velocities"])
        p,v=session.sources
        a=take(p,start[ids],WIDTH).reshape(-1,WIDTH,3)*(factor(p)*h/CM_PER_MPC)
        b=take(v,start[ids],WIDTH).reshape(a.shape)*(factor(v,True)/1e5)
        actual=np.floor(a*NATIVE/L).astype(np.int64)
        assert np.max(abs(a-(ijk[ids,None]+.5)*L/NATIVE))<=L/NATIVE/2+.001
        assert np.isfinite(b).all()
        cropped=(a-ORIGIN*L/NATIVE).astype(np.float32)
        assert np.max(abs(actual-ijk[ids,None]))<2
        atomic_npz(target,indices=ids,native_ijk=ijk[ids],starts=start[ids],
                   positions=cropped,velocities=b.astype(np.float32),first=split_at(ijk[ids])==0)
        r=dict(name=target.name,sha256=sha(target),sites=len(ids),bytes=target.stat().st_size)
        write(receipt,r)
        if j%8==0:
            print("INDEPENDENT_MATTER",j,len(ids),round(monotonic()-t,2),flush=True)
        return r
    files=process_threads(enumerate(np.array_split(ordered,(len(ordered)+127)//128)),one,workers)
    d=dict(source=SNAPSHOT,phase_label="Flamingo_Gpc1",redshift=z,box_hmpc=L,
           native_cells_side=NATIVE,crop_origin_native=[ORIGIN]*3,
           native_crop_cells_side=SIDE,crop_box_hmpc=L*SIDE/NATIVE,rows_per_site=WIDTH,
           site_count=len(ordered),source_particle_count=int(count.sum()),plan_sha256=sha(plan),
           files=files,wall_seconds=monotonic()-t)
    write(folder/"matter-receipt.json",d)
    print("INDEPENDENT_MATTER_RECEIPT",d["site_count"],d["wall_seconds"],flush=True)


def halos(folder,workers):
    z,h,L,*_=geometry()
    catalogue=load(CATALOGUE)
    n=catalogue["InputHalos/IsCentral"].shape[0]
    lo=ORIGIN*L/NATIVE
    hi=(ORIGIN+SIDE)*L/NATIVE
    session=local()
    t=monotonic()
    margin=2e-5
    def one(job):
        i,(left,right)=job
        target=folder/f"haloes-{i:03d}.npz"
        receipt=target.with_suffix(".json")
        old=resume(target,receipt)
        if old is not None:
            return old
        if not hasattr(session,"sources"):
            s=load(CATALOGUE)
            session.sources=tuple(s[k] for k in ("InputHalos/IsCentral","SO/200_crit/TotalMass",
                                      "BoundSubhalo/CentreOfMass","BoundSubhalo/CentreOfMassVelocity"))
        central,mass,coord,vel=session.sources
        block=slice(left,right)
        m=np.asarray(mass[block],float)*(factor(mass,True)*h/GRAMS_PER_SOLAR_MASS)
        select=(central[block]==1)&(m>=5e11)&(m<2e12)
        x=np.asarray(coord[block],float)*(factor(coord)*h/CM_PER_MPC)
        assert np.isfinite(x).all()
        select=select&np.all((x>=lo)&(x<hi),axis=1)
        display=x[select]-lo
        assert np.all((display>=0)&(display<hi-lo+margin))
        v=np.asarray(vel[block],float)[select]*(factor(vel,True)/1e5)
        assert np.isfinite(v).all()
        atomic_npz(target,index=np.flatnonzero(select)+left,position=display.astype(np.float32),
                   velocity=v.astype(np.float32),mass=m[select])
        r=dict(name=target.name,sha256=sha(target),first_source_row=left,
               source_rows=right-left,hosts=int(select.sum()),bytes=target.stat().st_size)
        write(receipt,r)
        print("INDEPENDENT_HALOES",i,r["hosts"],round(monotonic()-t,1),flush=True)
        return r
    bs=262144
    sizes=[(j,min(j+bs,n)) for j in range(0,n,bs)]
    files=process_threads(enumerate(sizes),one,workers)
    assert sum(a["source_rows"] for a in files)==n
    report=dict(source=CATALOGUE,phase_label="Flamingo_Gpc1",redshift=z,box_hmpc=L,
                crop_box_hmpc=hi-lo,source_catalogue_rows=n,files=files,
                hosts=sum(a["hosts"] for a in files),wall_seconds=monotonic()-t)
    write(folder/"haloes-receipt.json",report)
    print("INDEPENDENT_HALO_RECEIPT",report["hosts"],report["wall_seconds"],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path);p.add_argument("product",choices=("matter","haloes"))
    p.add_argument("--workers",type=int,default=4)
    a=p.parse_args()
    a.folder.mkdir(parents=True,exist_ok=True)
    (matter if a.product=="matter" else halos)(a.folder,a.workers)
