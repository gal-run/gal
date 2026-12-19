"""A sound-horizon-free geometry control on the original SDSS-IV DR16 Ly-alpha grids."""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import gzip,json
import numpy as np
V=Path(__file__).resolve().parents[1]
def main():
    inp=json.loads((V/"inputs/rolling-ap-inputs.json").read_text());rows=[]
    for key,rec in sorted(inp["samples"].items()):
        data=gzip.decompress((V/"inputs"/rec["local"]).read_bytes())
        assert sha256(data).hexdigest()==rec["sha256"] and b'z=2.334' in data.splitlines()[0]
        points=np.loadtxt(BytesIO(data));x=np.unique(points[:,0]);y=np.unique(points[:,1])
        assert len(x)*len(y)==len(points)==2500
        grid=np.full((len(x),len(y)),np.nan);grid[np.searchsorted(x,points[:,0]),np.searchsorted(y,points[:,1])]=points[:,2]
        assert np.all(np.isfinite(grid)) and np.min(grid)>0
        dz=-2*np.log(grid/grid.max());a,b=np.unravel_index(np.argmin(dz),dz.shape)
        minratio=float(x[0]/y[-1]);assert minratio>2.334 and np.min(points[:,0]-2.334*points[:,1])>0
        rows.append(dict(label="Forest auto-correlation" if key=="LYAUTO" else "Quasar cross-correlation",x=x.tolist(),y=y.tolist(),
                         dchi=dz.tolist(),peak=[x[a],y[b]],minimum_grid_ratio=minratio,profile="outside released grid"))
    z=inp["z"];offset=inp["DM"]-z*inp["DH"];sigma=inp["sDM"]+z*inp["sDH"]
    out=dict(contours=rows,source=inp["doi"],publication_redshift=z,grid_redshift=2.334,DM_over_DH=inp["DM"]/inp["DH"],contrast=offset,
             conservative_local_sigma_upper=sigma,contrast_in_local_errors=offset/sigma,global_tail_probability=None)
    (V/"results/rolling-ap.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print("AP",out["DM_over_DH"],offset,sigma,offset/sigma,[v["minimum_grid_ratio"] for v in rows])
if __name__=="__main__":main()
