"""Fit the published E325 stellar velocities and test a broad projected dynamical mass.

The likelihood is a spherical isotropic Jeans control using Fig. 4 and Table S1.
The light deflection is kept fixed when the dynamical potential is changed.
"""
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.integrate import quad
from scipy.optimize import nnls, minimize
from scipy.special import gammainc, ndtr, roots_legendre

G = 4.30091727003628e-6


def fit_control(data):
    rows=data["rows"]
    scale=data["ring_kpc"]/data["ring_arcsec"]
    RE=data["ring_kpc"]; lens=data["lens_mass_solar"]
    r=np.array([q["radius_arcsec"]*scale for q in rows])
    obs=np.array([q["dispersion_km_s"] for q in rows])
    err=np.array([q["stat_sigma_km_s"] for q in rows])
    phot=data["light_MGE"]; lum=np.array(phot["relative_flux"],float)
    widths=scale*np.array(phot["major_axis_sigma_arcsec"])*np.sqrt(phot["axis_ratio"])
    local=[0.,.13,.40,.90,1.9,4.5,12.]
    exterior=[25.,50.,100.,300.,1000.]
    basis=local+exterior
    fractions=np.array([1. if a==0 else -np.expm1(-RE**2/(2*a*a)) for a in basis])
    def rho(x):
        return np.sum(lum/((2*np.pi)**1.5*widths**3)*np.exp(-.5*(x[...,None]/widths)**2),axis=-1)
    def light(x):
        return np.sum(lum/(2*np.pi*widths**2)*np.exp(-.5*(x[...,None]/widths)**2),axis=-1)
    def mu(x,a):
        return np.ones_like(x) if a==0 else gammainc(1.5,.5*(x/a)**2)
    # z=R sinh(u) removes the line-of-sight Jeans projection singularity.
    def projected(R,order):
        nodes,w=roots_legendre(order);end=np.arccosh(65/R)
        u=end[:,None]*(1+nodes)/2
        rr=R[:,None]*np.cosh(u)
        base=G*lens*end[:,None]*np.tanh(u)**2*rho(rr)*w
        return np.column_stack([np.sum(base*mu(rr,a),axis=1)/frac for a,frac in zip(basis,fractions)])
    native=np.geomspace(1e-6,40,1400)
    J=projected(native,150)
    I=light(native)
    # A square pixel integrated with the two-dimensional Gaussian seeing.
    fwhm=data["psf_fwhm_arcsec"]*scale;seeing=fwhm/(2*np.sqrt(2*np.log(2)))
    half=data["spaxel_arcsec"]*scale/2
    # Recover the square detector lattice from the three nearest reported radii.
    p=data["spaxel_arcsec"];rs=sorted(q["radius_arcsec"] for q in rows)
    cell=np.array([(p*p+rs[0]**2-rs[i]**2)/(2*p) for i in (1,2)])
    grid=np.array([cell+p*np.array([i,j]) for i in range(-8,9) for j in range(-8,9)])
    radius_grid=np.linalg.norm(grid,axis=1)
    candidates=[grid[abs(radius_grid-rad/scale)<2e-6] for rad in r]
    assert all(len(q)>0 for q in candidates)
    lattice_error=float(max(max(abs(np.linalg.norm(q,axis=1)-rad/scale)) for q,rad in zip(candidates,r)))
    assert lattice_error<2e-6
    # Integrate around the galaxy center. The central black-hole cusp is
    # logarithmic and multiplied by r dr; no square pixel samples the cusp
    # at a single grid point. Use the measured orientation of every pixel.
    def observed(nrad,nang):
        nodes,weights=roots_legendre(nrad);theta=2*np.pi*np.arange(nang)/nang
        cs,sn=np.cos(theta),np.sin(theta)
        out=[]
        for options,rad in zip(candidates,r):
            reach=np.sqrt(2)*half+8*seeing
            boundaries=np.unique(np.maximum(0,[0,rad-reach,rad-half,rad,rad+half,rad+reach]))
            # The tails below rad-reach and above rad+reach are negligible.
            lo=boundaries[:-1];hi=boundaries[1:];keep=(hi>max(0,rad-reach))
            lo,hi=lo[keep],hi[keep]
            rr=((hi+lo)[:,None]/2+(hi-lo)[:,None]/2*nodes).ravel()
            rw=((hi-lo)[:,None]/2*weights).ravel()
            prob=lambda v:ndtr((v+half)/seeing)-ndtr((v-half)/seeing)
            kernel=0.
            for xc,yc in scale*options:
                dx=rr[:,None]*cs-xc;dy=rr[:,None]*sn-yc
                kernel+=np.mean(prob(dx)*prob(dy),axis=1)/len(options)
            kern=(2*np.pi/(2*half)**2)*rr*rw*kernel
            assert abs(np.sum(kern)-1)<1e-7
            logs=np.log(rr)
            intensity=kern@np.interp(logs,np.log(native),I)
            out.append([kern@np.interp(logs,np.log(native),col)/intensity for col in J.T])
        return np.array(out)
    design=observed(38,160);control=observed(72,256)
    conv=float(np.max(abs(control-design)/np.maximum(1.,abs(control))))
    design=control
    # Independent Abel integral at multiple radii, in direct line-of-sight distance.
    checks=[]
    for rad,idx in ((.12,0),(.8,3),(2.,6),(3.2,10)):
        val=2*G*lens/fractions[idx]*quad(lambda z:float(rho(np.hypot(rad,z))*mu(np.hypot(rad,z),basis[idx])*z*z/np.hypot(rad,z)**3),
            0,65,epsabs=2e-13,epsrel=3e-10)[0]
        val2=projected(np.array([rad]),130)[0,idx]
        checks.append(float(abs(val/val2-1)))
    assert max(checks)<1e-8 and conv<.008
    def solve(X,total=None,fixed=None):
        fixed=np.zeros_like(obs) if fixed is None else fixed
        # Positive square-root model evaluated directly in the published velocity units.
        err2=2*obs*err
        a0=nnls(X/err2[:,None],(obs**2-fixed)/err2,maxiter=500)[0]
        if total is not None:
            a0=a0*(total/sum(a0)) if sum(a0)>0 else np.full(X.shape[1],total/X.shape[1])
        def values(a):
            pred=np.sqrt(np.maximum(X@a+fixed,1e-14))
            h=(pred-obs)/err
            return float(h@h),X.T@(h/(err*pred))
        constraints=[] if total is None else [dict(type="eq",fun=lambda a:sum(a)-total,jac=lambda a:np.ones_like(a))]
        res=minimize(lambda a:values(a)[0]/len(obs),a0,jac=lambda a:values(a)[1]/len(obs),
                     bounds=[(0,None)]*len(a0),constraints=constraints,method="SLSQP",
                     options=dict(ftol=3e-12,maxiter=1800))
        assert res.success,res.message
        return res.x,values(res.x)[0]
    A=design[:,:len(local)];a,chi=solve(A);pred=np.sqrt(A@a)
    base=float(sum(a))
    # Put explicit models on opposite sides before applying an exterior perturbation.
    lo_coeff,lo_chi=solve(A,1.20)
    lo=np.sqrt(A@lo_coeff)
    extra_pair=.30
    comparisons=[]
    for j,s in enumerate(exterior,start=len(local)):
        X=np.column_stack([A,design[:,j]])
        q,c=solve(X);eq,ce=solve(X,4/3)
        extra=max(.5,4/3-base+.05)
        alt=np.sqrt(pred**2+extra*design[:,j]);delta=(alt-pred)/err
        mtot=extra*lens/fractions[j]
        high=np.sqrt(lo**2+extra_pair*design[:,j])
        comparisons.append(dict(matched_pair_hi_lo_chi2=[float(np.sum(((high-obs)/err)**2)),lo_chi],
                   matched_pair_radius_mass_ratios=[1.20,1.50],
                   matched_pair_max_delta_km_s=float(max(high-lo)),matched_pair_delta_vector_sigma=float(np.linalg.norm((high-lo)/err)),
                   matched_pair_added_total_solar=float(extra_pair*lens/fractions[j]),
                   scale_kpc=s,free_projected_mass_ratio=float(sum(q)),free_chi2=c,
                   threshold_chi2=ce,threshold_delta_chi2=ce-c,threshold_coefficients=eq.tolist(),
                   fixed_baseline_extra_mass_ratio=extra,alternative_mass_ratio=base+extra,
                   additional_total_mass_solar=mtot,additional_central_abs_potential_over_c2=float(np.sqrt(2/np.pi)*G*mtot/(s*299792.458**2)),
                   largest_dispersion_change_km_s=float(max(alt-pred)),kinematic_delta_vector_sigma=float(np.linalg.norm(delta)),
                   projected_gamma_alternative=2/(base+extra)-1,
                   projected_extra_mass_per_unit_total=fractions[j]))
    abc,ce0=solve(A,4/3)
    return dict(source="Fig. 4 markers in primary E325 paper; isotropic spherical control",number_of_points=len(obs),
                local_basis_kpc=local,local_aperture_fractions=a.tolist(),local_projected_mass_ratio=base,
                local_effective_gradient_ratio=2/base-1,local_chi2=chi,local_threshold_chi2=ce0,
                independent_Abel_relative_errors=checks,resolution_and_orientation_fraction=conv,lattice_max_error_arcsec=lattice_error,pixel_offset_arcsec=cell.tolist(),ambiguous_pixels=sum(len(o)>1 for o in candidates),broad_halos=comparisons,
                radii_kpc=r.tolist(),measured_velocities=obs.tolist(),local_predictions_km_s=pred.tolist(),
                threshold_predictions_km_s=np.sqrt(np.column_stack([A,design[:,-1]])@np.array(comparisons[-1]["threshold_coefficients"])).tolist(),
                ring_mass_reported_fraction=data["lens_mass_sigma_solar"]/lens,template_systematic_fraction=data["template_systematic_fraction"],
                original_central_gamma_control=dict(value=.97,sigma=.09,meaning="Published constant-slip analysis only"),
                conventions="f = projected dynamical mass / GR-equivalent mass of the ring; geometric criterion f < 4/3. Dispersion covariance beyond plotted statistical bars is unavailable. The positive broad halo changes the dynamical potential; compensating spatial slip keeps the whole light potential fixed. This is an inverse-problem test, not a construction of a consistent gravity action.")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);a=p.parse_args()
    dat=json.loads((Path(__file__).resolve().parents[1]/"inputs/aperture-e325.json").read_text())
    a.out.write_text(json.dumps(fit_control(dat),indent=2)+"\n")
