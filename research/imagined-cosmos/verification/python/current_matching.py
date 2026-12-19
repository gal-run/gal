"""Independent radial spectral tests of which current ambiguities matter spectroscopy could see."""
import json
from pathlib import Path
import numpy as np
from scipy.linalg import eigh_tridiagonal,eigh
from scipy.special import roots_legendre
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parents[1]
def run():
    cfg=json.loads((ROOT/"inputs/current-cones.json").read_text())["gft"]
    tides=json.loads((ROOT/"results/current-cones-tides.json").read_text())
    star=cfg["test_volume"];w=.22;hbar2=cfg["q2"];offset=cfg["vacuum_offset"]
    U=lambda r:offset-.75*r*r-.75*r**6+.075*r**8
    E=tides["unshifted_charge"]
    # s'=2 r r', with angular charge fixed.
    sd=2*np.sqrt(star)*np.sqrt(2*(E-U(np.sqrt(star)))-hbar2/star)
    norm=(w/sd)**4/24
    def shape(r):
        x=(r*r-star)/w;y=np.clip(x*x,0,1)
        return norm*y*y*(1-y)**6
    domain=4.6;count=23;Fmax=norm*3**6/4**8
    b1,b2=(t["F_fourth"] for t in tides["improved_twins"]);db=b1-b2
    def fd(N,shift=0.,K=0.):
        h=domain/(N+1);r=np.arange(1,N+1)*h;off=np.full(N-1,-hbar2/(2*h*h));f=shape(r)
        diag=hbar2/(h*h)+hbar2*.75/(2*r*r)+U(r)+shift+K*f
        ev,vec=eigh_tridiagonal(diag,off,select="i",select_range=(0,count-1),lapack_driver="stebz",tol=1e-11)
        return ev,f@(vec*vec)
    def galerkin(nb,order):
        # Split quadrature at the compact source boundaries.
        knots=[0,np.sqrt(star-w),np.sqrt(star+w),domain];xx,ww=roots_legendre(order)
        r=np.concatenate([(a+b)/2+(b-a)*xx/2 for a,b in zip(knots[:-1],knots[1:])])
        weights=np.concatenate([(b-a)*ww/2 for a,b in zip(knots[:-1],knots[1:])])
        n=np.arange(1,nb+1);D=np.sqrt(2/domain)*np.sin(np.outer(r,n*np.pi/domain))
        V=U(r)+hbar2*.75/(2*r*r);F=shape(r)
        M=np.diag(hbar2*(n*np.pi/domain)**2/2)+D.T@((weights*V)[:,None]*D)
        es,v=eigh(M,subset_by_index=(0,count-1))
        return es,(weights*F)@((D@v)**2)
    coarse=fd(1600);fine=fd(3200);rich=(4*fine[1]-coarse[1])/3
    es,g=galerkin(175,480);es2,g2=galerkin(245,590)
    diffs=db*np.diff(g2);index=int(np.argmax(abs(diffs)))
    shift,shf=fd(3200,shift=.75)
    probes=[]
    for test in (1e5,3e5,1e6):
        ep,_=fd(3200,K=test);em,_=fd(3200,K=-test)
        derivative=(np.diff(ep)-np.diff(em))/(2*test)
        probes.append(dict(source=test,strongest_per_unit_coefficient=float(derivative[index]),relative_error=float(abs(derivative[index]/np.diff(fine[1])[index]-1))))
    def rel(x):return float(abs(x/np.diff(g2)[index]-1))
    return dict(m=1,hbar_eff=float(np.sqrt(hbar2)),Rmax=domain,levels=count,microscopic_speed=sd,operator_norm=Fmax,
        positive_operator_bound_on_gap_slope_difference=abs(db)*Fmax,coefficients=[b1,b2],sampled_strongest_adjacent=[index,index+1],
        gap=es2[index+1]-es2[index],gap_derivative_difference=diffs[index],
        required_absolute_one_sigma_per_unit_reference_curvature=abs(diffs[index])/3,
        most_sensitive_levels_energy=es2[index:index+2].tolist(),ground_gap_difference=diffs[0],
        energies=es2.tolist(),gap_derivative_differences=diffs.tolist(),all_23_gap_slopes_method_max_abs=float(np.max(abs(db*np.diff(rich-g2)))),
        relative_errors_at_strongest=dict(fd1600=rel(np.diff(coarse[1])[index]),fd3200=rel(np.diff(fine[1])[index]),fd_extrapolation=rel(np.diff(rich)[index]),sine_175=rel(np.diff(g)[index])),
        common_shift_gap_max_abs=float(max(abs(np.diff(shift)-np.diff(fine[0])))),same_shape_max_abs=float(max(abs(shf-fine[1]))),
        finite_source_checks=probes)
if __name__=="__main__":print(json.dumps(run(),indent=2))
