"""Measure transverse velocity power in the independent dense Sahyadri check."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.fft import rfftn

from joint_halo_study import as_json
from staggered_operator import hash_file


L = 200.
SNAPSHOT = 25
BANDS = {"science":(.03,.10), "short":(.114,.182), "extended":(.182,.24)}


def measure(field):
    v=np.asarray(field)
    n=v.shape[1]
    assert v.shape==(3,n,n,n)
    ft=rfftn(v,axes=(1,2,3))/n**3
    k=np.fft.fftfreq(n)*n*(2*np.pi/L)
    h=np.fft.rfftfreq(n)*n*(2*np.pi/L)
    xyz=np.broadcast_arrays(k[:,None,None],k[None,:,None],h[None,None,:])
    rad=np.sqrt(sum(q*q for q in xyz))
    d=np.where(rad>0,rad,1)
    direction=[q/d for q in xyz]
    line=sum(q*x for q,x in zip(direction,ft))
    sin2=np.full(len(h),2.)
    sin2[0]=1.
    if n%2==0:
        sin2[-1]=1.
    norm=np.sum(np.abs(ft)**2,axis=0)
    normal=np.abs(line)**2
    curl=np.cross(np.stack(direction,axis=-1),np.moveaxis(ft,0,-1))
    cross=np.sum(np.abs(curl)**2,axis=-1)
    result={}
    for name,(lo,hi) in BANDS.items():
        select=(rad>lo)&(rad<=hi)
        plane=np.broadcast_to(sin2,rad.shape)[select]
        p_par=float(plane @ normal[select])
        p_perp=float(plane @ cross[select])
        p_all=float(plane @ norm[select])
        assert abs(p_all-(p_par+p_perp))<5e-13*p_all
        result[name]=dict(independent_lattice_pairs=int(np.count_nonzero(select&(xyz[2]>0)))+
                          int(np.count_nonzero(select&(xyz[2]==0)))//2,
                          longitudinal_variance=p_par,transverse_variance=p_perp,
                          transverse_rms_to_longitudinal=float(np.sqrt(p_perp/p_par)),
                          transverse_fraction_of_velocity_variance=p_perp/p_all)
    return result


def run(source,out):
    z=float(json.loads((source/"epochs.json").read_text())[str(SNAPSHOT)])
    assert abs(z-2.2559480881413783)<1e-10
    meshes={}
    for n in (64,96,128):
        path=source/f"field-{SNAPSHOT}-{n}.npy"
        data=np.load(path,mmap_mode="r",allow_pickle=False)
        meshes[str(n)]=dict(sha256=hash_file(path),bands=measure(data))
    record=dict(box_hmpc=L,z=z,meshes=meshes,snapshot=SNAPSHOT,wavenumber_bands=BANDS,
                method="Fourier projections of the periodic particle momentum divided by mass on CIC mesh nodes.",
                scope="Measures the deposited velocity field. Streams, mass weighting, mesh effects and physical vorticity are not separately identified.")
    as_json(out,record)
    print("TRANSVERSE_VELOCITY",z,{n:{key:r["transverse_rms_to_longitudinal"] for key,r in d["bands"].items()}
                                  for n,d in meshes.items()},flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("destination",type=Path)
    a=p.parse_args();run(a.source,a.destination)
