"""Conserved charge trajectories and observational controls in a rolling model.

Run with SciPy and NumPy. All input densities are in units of the supplied
late-time reference density. No cosmological measurement sets its value.
"""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import gzip
import json
import math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.interpolate import RegularGridInterpolator

V = Path(__file__).resolve().parents[1]
M0, LAMBDA, CHARGE = 3 / 7, 0.5, (3 / 7) / 4
GRID_Z = 2.334
POWERS = (0.0, 0.125, 0.25, 0.375, 0.5, 0.75, 1.0)
TRANSITION_START, WIDTH, RELEASE = -0.4, 0.2, 0.2

def material(N, scenario):
    m = M0 * math.exp(-3*N)
    r = M0 * 1e-4 * math.exp(-4*N) if scenario != 'dust' else 0.0
    T = 1.1 if scenario == 'shift' else 1.0
    if scenario == 'transfer':
        u = min(1.0, max(0.0, (N-TRANSITION_START)/WIDTH))
        T += RELEASE*(1-u*u*(3-2*u))
        if u:
            dilution = math.exp(-4*(N-TRANSITION_START))
            addition = quad(lambda t: math.exp(4*WIDTH*t)*6*t*(1-t),0,u,
                            epsabs=1e-13)[0]
            r += RELEASE*dilution*addition
    return m, r, T

def shapes(x, p):
    z = LAMBDA * np.exp(p*x)
    k = -LAMBDA*x if p == 0 else -LAMBDA*np.expm1(p*x)/p
    return z, k

def fields(N, x, p, scenario):
    m, r, T = material(N, scenario)
    z, k = shapes(x, p)
    h = 1 + CHARGE/LAMBDA*np.exp(-3*N + (0.5-p)*x)
    residual = h*h-m-r-T-2*z*(h-1)+k
    return h,z,residual

def state(N, p, scenario):
    """Strictly healthy kinetic root. Analytic turning points partition the real x axis."""
    m,r,T=material(N,scenario)
    R=m+r+T
    def residual(x):
        h,z,y=fields(N,x,p,scenario)
        return y
    bounds=[-80.0,80.0]
    # With this family the derivative of the Friedmann residual changes
    # sign only when z=(1-2p)(h-1).
    if p < 0.5 and p != 0.25:
        x0=(math.log((1-2*p)*CHARGE/LAMBDA**2)-3*N)/(2*p-.5)
        if bounds[0]<x0<bounds[1]:bounds.insert(1,x0)
    roots=[]
    for left,right in zip(bounds,bounds[1:]):
        if np.signbit(residual(left))==np.signbit(residual(right)):continue
        x=brentq(residual,left,right,xtol=2e-13)
        h,z,_=fields(N,x,p,scenario)
        P=z*(z-(1-2*p)*(h-1))
        if P > 0:roots.append((x,h,z,P))
    if not roots:return None
    assert len(roots)==1
    x,h,z,P=roots[0]
    W=3*m+4*r
    xp=z*(W-6*(h-1)*(h-z))/(h*P)
    hp=(h-1)*(-3+(.5-p)*xp)
    den=(h-z)**2
    grad=z*(h-z-3-h*hp/(h-1))
    return dict(x=float(x),h=float(h),z=float(z),hp=float(hp),xp=float(xp),
                kinetic=float(3*P/den),gradient=float(grad/den),matter_fraction=float(m/h**2),
                mixing=float(2*z/h),vacuum_window=bool(0<z<1),T=float(T),radiation=float(r))

def archived_profile(ratio):
    """Minimize the piecewise bilinear interpolant of the released -2 log likelihood."""
    src=json.loads((V/'inputs/rolling-ap-inputs.json').read_text());out={}
    for key,rec in sorted(src['samples'].items()):
        data=gzip.decompress((V/'inputs'/rec['local']).read_bytes())
        assert sha256(data).hexdigest()==rec['sha256']
        points=np.loadtxt(BytesIO(data));dm=np.unique(points[:,0]);dh=np.unique(points[:,1])
        grid=np.empty((len(dm),len(dh)))
        grid[np.searchsorted(dm,points[:,0]),np.searchsorted(dh,points[:,1])]=points[:,2]
        logl=-2*np.log(grid/grid.max())
        interp=RegularGridInterpolator((dm,dh),logl,bounds_error=False,fill_value=np.nan)
        lo=max(dh[0],dm[0]/ratio);hi=min(dh[-1],dm[-1]/ratio)
        if lo>=hi:
            out[key]=dict(in_grid=False);continue
        boundaries=np.unique([lo,hi,*[t for t in dh if lo<t<hi],*[t for t in dm/ratio if lo<t<hi]])
        def value(v):return float(interp([[min(dm[-1],max(dm[0],ratio*v)),min(dh[-1],max(dh[0],v))]])[0])
        best=min((value(v),v) for v in boundaries)
        for a,b in zip(boundaries,boundaries[1:]):
            sol=minimize_scalar(value,bounds=(a,b),method='bounded',options={'xatol':1e-12})
            if sol.fun<best[0]:best=(sol.fun,sol.x)
        out[key]=dict(in_grid=True,profile_dchi2=float(best[0]),DH=float(best[1]),DM=float(ratio*best[1]))
    return out

def scan(p,scenario):
    # Scan from the vacuum toward high redshift along its connected, continuous branch.
    nodes=np.unique(np.r_[np.linspace(3,-4,421),0,-math.log1p(GRID_Z)])[::-1]
    points=[];first=None;window_end=None;last=None
    for N in nodes:
        u=state(float(N),p,scenario)
        if u is None or u['gradient']<=0:
            left=float(N);right=last
            if right is not None:
                for _ in range(36):
                    mid=(left+right)/2;v=state(mid,p,scenario)
                    if v is not None and v['gradient']>0:right=mid
                    else:left=mid
            first=dict(cause='no positive-kinetic root within search' if u is None else 'gradient changes sign',
                       N_grid=float(N),redshift_edge=math.expm1(-right) if right is not None else None)
            break
        if not u['vacuum_window'] and window_end is None:window_end=float(math.expm1(-N))
        # Store one point per 0.1 e-fold, the two measurement nodes, and endpoints.
        if len(points)==0 or abs(float(N)-points[-1]['N'])>.0999 or N in (0,-math.log1p(GRID_Z)):
            points.append({'N':float(N),**u})
        last=float(N)
    covers=last is not None and last <= -math.log1p(GRID_Z)
    ratio=None
    if covers:
        end=state(-math.log1p(GRID_Z),p,scenario)
        integral=quad(lambda zz:1/state(-math.log1p(zz),p,scenario)['h'],0,GRID_Z,
                      epsabs=1e-8,points=([math.expm1(.2),math.expm1(.4)] if scenario=='transfer' else None))[0]
        ratio=float(end['h']*integral)
    return dict(p=p,scenario=scenario,points=points,edge=first,first_vacuum_window_failure=window_end,
                covers_grid=covers,DM_over_DH=ratio,grid_profile=archived_profile(ratio) if covers else None)

def main():
    curves=[scan(p,k) for p in POWERS for k in ('dust','radiation','shift','transfer')]
    # Exact dust distance extends mathematically into the negative kinetic region.
    h=lambda zz:math.sqrt(1+M0*(1+zz)**3)
    ap=h(GRID_Z)*quad(lambda zz:1/h(zz),0,GRID_Z,epsabs=2e-13)[0]
    qcd=json.loads((V/'inputs/charged-isospin-inputs.json').read_text());lattice={}
    for k,d in qcd['datasets'].items():
        raw=(V/'inputs'/d['file']).read_bytes();assert sha256(raw).hexdigest()==d['sha256']
        x,n,dn=np.loadtxt(BytesIO(raw)).T
        lattice[k]=dict(rows=len(x),above_onset_rows=int(sum(x>.5)),
                       above_onset_central_positive=int(sum((x>.5)&(n>0))),
                       above_onset_lower_2err_positive=int(sum((x>.5)&(n-2*dn>0))),
                       near_unit_mu=dict(mu=float(x[-1]),density=float(n[-1]),error=float(dn[-1])))
    data=dict(parameters=dict(m0=M0,z_vac_reference=LAMBDA,charge=CHARGE,grid_z=GRID_Z,
         max_abs_log_X=80,transfer=dict(start=TRANSITION_START,width=WIDTH,release=RELEASE)),
         exact=dict(global_supremum_h=math.sqrt(5),global_supremum_m=4,
         baseline_critical_h=math.sqrt(1+4*LAMBDA),baseline_redshift=(4*LAMBDA/M0)**(1/3)-1,
         supremum_redshift=(4/M0)**(1/3)-1,grid_h=h(GRID_Z),ap=ap,profiles=archived_profile(ap)),
         curves=curves,lattice=lattice)
    (V/'results/charged-dust.json').write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print('EXACT',data['exact']);print('LATTICE',lattice)
    for c in curves:print('CURVE',c['p'],c['scenario'],c['covers_grid'],c['DM_over_DH'],c['edge'],c['first_vacuum_window_failure'])
if __name__=='__main__':main()
