"""Audit the actual apertures and macrocell weights before fitting the velocity fields."""
import argparse
import json
from pathlib import Path

import numpy as np

from joint_halo_fit import weights
from joint_halo_study import as_json, scene
from window_cutoff_study import PHASE_SEED, lineage


def inspect(data):
    p=data["particles"]
    h=data["halo"][:,:3]
    size=float(data["box"])
    side=round(len(p)**(1/3))
    assert side**3==len(p)
    macro=np.minimum((h*4/size).astype(int),3)
    block=macro[:,0]*16+macro[:,1]*4+macro[:,2]
    freq=2*np.pi*side/size
    # The modulus is the normalized weighted window at one reciprocal grid step.
    aliases=np.abs(np.mean(np.exp(1j*freq*p),axis=(0,1)))
    extent=np.ptp(p,axis=1)
    hreport={}
    for case in ("main","alternate"):
        mask=data[case]
        w=weights(mask,block)
        selected=np.bincount(block[mask],minlength=64)
        ac=np.abs(w @ np.exp(1j*freq*h))
        hreport[case]=dict(count=int(mask.sum()),filled_macrocell_count=int(np.count_nonzero(selected)),
                           median_hosts_per_filled_macrocell=float(np.median(selected[selected>0])),
                           min_max_hosts_in_filled_macrocell=[int(selected[selected>0].min()),int(selected.max())],
                           effective_count=float(1/(w@w)),native_grid_wave_window_modulus=ac.tolist())
    return dict(side=side,cell_width_hmpc=size/side,
                measured_aperture_extent_median_hmpc=np.median(extent,axis=0).tolist(),
                particle_native_grid_wave_window_modulus=aliases.tolist(),halo_windows=hreport)


def run(root,out):
    records={}
    for phase in PHASE_SEED:
        path,receipt=lineage(root,phase)
        r=inspect(scene(path))
        records[phase]=dict(source=receipt,geometry=r)
        print("GEOMETRY",phase,json.dumps(r,separators=(",",":")),flush=True)
    as_json(out,records)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("destination",type=Path)
    args=p.parse_args()
    run(args.root,args.destination)
