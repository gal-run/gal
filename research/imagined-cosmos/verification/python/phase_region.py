"""Propagate published contour geometry, conditional on the remaining lab inputs; no posterior reweighting."""
import json
import numpy as np
from scipy.optimize import brentq
from numpy.polynomial.legendre import leggauss
from phase_matrix import Phase,V,reference,save,INPUT

def contained(points,groups):
    x,y=points.T;out=np.zeros(len(x),bool)
    for group in groups:
        parity=np.zeros(len(x),bool)
        for path in group:
            a,b=path[-1]
            for c,d in path:
                if b!=d:parity^=((b>y)!=(d>y)) & (x<(c-a)*(y-b)/(d-b)+a)
                a,b=c,d
        out|=parity
    return out

z,w=leggauss(80);u=(z+1)/2
t=u*u/(1-u);weight=(w/2)*(2*u-u*u)/(1-u)**2*t
def local(m,s,g):
    scale=m.scale+s;f=t[:,None]+(s+m.offset)/scale
    return g*scale**2/(32*np.pi**2)*sum(weight*np.log1p(m.B*(1-m.cos)/scale**3/np.prod(f,axis=1)))

def evaluate(order,point):
    dp,s23=point;m=Phase(order,delta=dp*np.pi,s23=s23);ref=reference()
    ratio=local(m,m.shift,2)/ref;row=[*point,ratio]
    for g in (2,4):
        if ratio*g/2<1:row.extend([None,None,None]);continue
        s=brentq(lambda s:local(m,s,g)/ref-1,m.shift,1.,xtol=2e-15)
        mass=np.sqrt(s+m.offset);terms=abs(m.U[0])**2*mass
        row.extend([m.beta(s),sum(mass),max(0.,2*max(terms)-sum(terms))])
    return row
def main():
    regions=json.loads((V/"inputs/phase-contours.json").read_text())["contours"]
    grid=np.array([(x,y) for x in np.linspace(-1,1,161) for y in np.linspace(.375,.625,61)]);result={}
    for order,groups in regions.items():
        cache={};rows={}
        for k,polys in groups.items():
            vertices=[p for group in polys for polygon in group for p in polygon]
            points={tuple(np.round(p,8)) for p in list(grid[contained(grid,polys)])+vertices}
            for pt in sorted(points-set(cache)):cache[pt]=evaluate(order,pt)
            v=np.array([cache[pt] for pt in sorted(points)],float);ext={}
            for i,label in enumerate(["majorana_max_ratio","majorana_beta","majorana_sum","majorana_doublebeta_floor","dirac_beta","dirac_sum","dirac_hypothetical_floor"],2):
                if i==8:continue
                if np.any(np.isfinite(v[:,i])):
                    lo=v[np.nanargmin(v[:,i])];hi=v[np.nanargmax(v[:,i])]
                    ext[label]=[[*lo[:2],lo[i]],[*hi[:2],hi[i]]]
                    for a in (lo,hi):
                        m=Phase(order,delta=a[0]*np.pi,s23=a[1])
                        np.testing.assert_allclose(m.gap(m.cos,m.shift)/reference(),a[2],atol=2e-7,rtol=1e-7)
                        if label.endswith("beta") and i in (3,6):
                            s=m.match(m.cos,2 if i==3 else 4)
                            np.testing.assert_allclose(m.beta(s),a[i],atol=1e-8)
            rows[k]=dict(sample_count=len(v),matches_majorana=int(sum(np.isfinite(v[:,3]))),ranges=ext)
            print("REGION",order,k,len(v),{n:[round(x[-1],7) for x in pair] for n,pair in ext.items()},flush=True)
        result[order]=rows
    save("region",dict(conditional_slices=result,step_delta_pi=.0125,step_s23=.25/60,
         source="Published shaded Bayesian regions; grid and all vector vertices. Extrema sampled, no likelihood for derived quantity."))
if __name__=="__main__":main()
