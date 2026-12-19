"""Profile the native eBOSS Ly-alpha auto and cross grids over one sound ruler."""
from gzip import decompress
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from scipy.interpolate import RegularGridInterpolator, RectBivariateSpline
from scipy.optimize import brentq, minimize_scalar


SOURCES = {
    "sdss_DR16_LYAUTO_BAO_DMDHgrid.txt":"946c6e0ab0005c77a46132c0e821131dec506370fd8896a99b2346828d7ddfa0",
    "sdss_DR16_LYxQSO_BAO_DMDHgrid.txt":"0441c8c7dac365ec915a5197d7666d60442ff271a8c2cc916a85a243819781f1",
}


def load_grids(folder):
    axes = None
    total = None
    rows = {}
    for name,digest in SOURCES.items():
        native=decompress((folder/(name+".gz")).read_bytes())
        assert sha256(native).hexdigest()==digest
        points=np.loadtxt(BytesIO(native))
        dm,dh,relative=points.T
        x,y=np.unique(dm),np.unique(dh)
        assert len(points)==len(x)*len(y) and np.all(relative>0)
        p=np.full((len(x),len(y)),np.nan)
        p[np.searchsorted(x,dm),np.searchsorted(y,dh)]=relative
        assert np.isfinite(p).all() and np.max(p)==1
        surface=-2*np.log(p)
        if axes is None:
            axes=(x,y)
            total=surface
        else:
            assert np.array_equal(x,axes[0]) and np.array_equal(y,axes[1])
            total=total+surface
        rows[name]={"rows":len(relative),"minimum_likelihood":float(np.min(p)),"sha256":digest}
    return *axes,total,rows


class Profile:
    def __init__(self,x,y,values):
        self.x=x
        self.y=y
        self.values=values
        self.scipy=RegularGridInterpolator((x,y),values,method="linear",bounds_error=False,fill_value=None)
        self.cubic=RectBivariateSpline(x,y,values,s=0)
        best=np.unravel_index(np.argmin(values),values.shape)
        self.minimum=float(values[best])
        self.f_best=float(x[best[0]]/y[best[1]])

    def bounds(self,f):
        return max(self.y[0],self.x[0]/f),min(self.y[-1],self.x[-1]/f)

    def direct(self,f,d):
        xx=f*d
        i=np.clip(np.searchsorted(self.x,xx,side="right")-1,0,len(self.x)-2)
        j=np.clip(np.searchsorted(self.y,d,side="right")-1,0,len(self.y)-2)
        s=(xx-self.x[i])/(self.x[i+1]-self.x[i])
        t=(d-self.y[j])/(self.y[j+1]-self.y[j])
        v=self.values
        return (1-s)*((1-t)*v[i,j]+t*v[i,j+1])+s*((1-t)*v[i+1,j]+t*v[i+1,j+1])

    def profile(self,f):
        lo,hi=self.bounds(f)
        if hi<=lo:
            raise ValueError("ray outside common released likelihood support")
        raw=np.r_[lo,self.y,self.x/f,hi]
        knots=np.unique(raw[(raw>=lo)&(raw<=hi)])
        left,right=knots[:-1],knots[1:]
        vals=self.direct(f,knots)
        mids=self.direct(f,(left+right)/2)
        # Within a rectangle the interpolant along a ray is a quadratic.
        second=2*(vals[:-1]+vals[1:]-2*mids)
        linear=vals[1:]-vals[:-1]-second
        frac=np.zeros_like(second)
        np.divide(-linear,2*second,out=frac,where=second>0)
        mask=(second>0)&(frac>0)&(frac<1)
        interior=left[mask]+(right[mask]-left[mask])*frac[mask]
        candidates=np.r_[knots,interior]
        best=int(np.argmin(self.direct(f,candidates)))
        d=float(candidates[best])
        return float(self.direct(f,d))-self.minimum,d

    def independent(self,f,cubic=False):
        lo,hi=self.bounds(f)
        def call(d):
            d=np.atleast_1d(d)
            if cubic:
                return self.cubic.ev(f*d,d)
            return self.scipy(np.column_stack((f*d,d)))
        grid=np.linspace(lo,hi,8193)
        values=call(grid)
        idx=int(np.argmin(values))
        left=grid[max(0,idx-1)]
        right=grid[min(len(grid)-1,idx+1)]
        optimized=minimize_scalar(lambda d:float(call(d)[0]),bounds=(left,right),method="bounded",
                                  options={"xatol":1e-13})
        assert optimized.success
        return float(min(optimized.fun,values[idx]))-self.minimum

    def interval(self,target):
        # Nearest threshold crossings around the global minimum.
        outer=[self.x[0]/self.y[-1],self.x[-1]/self.y[0]]
        bounds=[]
        for edge in outer:
            values=np.linspace(self.f_best,edge,151)[:-1]
            last=values[0]
            for current in values[1:]:
                if self.profile(current)[0]>=target:
                    bounds.append(brentq(lambda f:self.profile(f)[0]-target,min(last,current),max(last,current)))
                    break
                last=current
            else:
                bounds.append(None)
        return bounds


def main(frozen,folder,destination):
    forecast=json.loads(frozen.read_text())
    x,y,v,inputs=load_grids(folder)
    estimator=Profile(x,y,v)
    rows=[]
    all_errors=[]
    for model in forecast["models"]:
        def score(prediction):
            f=prediction["F"]
            delta,d=estimator.profile(f)
            independent=estimator.independent(f)
            error=abs(delta-independent)
            all_errors.append(error)
            assert error<2e-6
            return {"F":f,"profile_delta_chi2":delta,"best_common_DH_over_rd":d,
                    "independent_profile_delta_chi2":independent,
                    "cubic_log_surface_minus_bilinear_at_F":estimator.independent(f,cubic=True)-delta}
        rows.append({"zeta":model["zeta"],"central":score(model["central"]),
                     "stellar_age_sensitivity":[score(p) for p in model["stellar_age_sensitivity"]],
                     "formation_sensitivity":[score(p) for p in model["formation_sensitivity"]]})
    # Verify both sides of the computed profile interval with the independent optimizer.
    contours={str(c):estimator.interval(c) for c in [1,4,9]}
    for target,edges in contours.items():
        for edge in edges:
            if edge is not None:
                error=abs(estimator.independent(edge)-float(target))
                all_errors.append(error)
                assert error<2e-6
    lows=contours["1"]
    sigma=(lows[1]-lows[0])/2
    central=[m["central"] for m in rows]
    result={"survey":"SDSS-IV eBOSS DR16 Ly-alpha, z=2.334, auto and cross correlation",
            "official_directory":"https://svn.sdss.org/public/data/eboss/DR16cosmo/tags/v1_0_0/likelihoods/BAO-only/",
            "inputs":inputs,"best_joint_F_under_bilinear_log_interpolation":estimator.f_best,
            "grid_support":{"DM_over_rd":[float(x[0]),float(x[-1])],"DH_over_rd":[float(y[0]),float(y[-1])]},
            "profile_intervals_by_delta_chi2":contours,"models":rows,
            "fixed_flat_to_flux_separation_in_halfwidths":abs(central[2]["F"]-central[0]["F"])/sigma,
            "fixed_flat_to_flux_single_point_fractional_precision_for_3sigma":abs(central[0]["F"]-central[2]["F"])/(3*central[0]["F"]),
            "max_abs_profile_crosscheck":max(all_errors),
            "interpretation":"Conditional geometric predictions with one profiled acoustic ruler. A freely curved GR background duplicates each central metric. Profile contour widths describe the released pair of grids and are not a model discovery significance."}
    destination.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
