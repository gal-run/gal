"""An isospectral-at-calibration type-I seesaw counterexample, in eV units."""
from pathlib import Path
import json
import mpmath as mp
import numpy as np
from phase_matrix import Phase, V, reference

INPUT = json.loads((V / "inputs/weak-inputs.json").read_text())
CFG = INPUT["heavy"]


def save(name, obj):
    (V / "results" / f"weak-{name}.json").write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n")


def heavy_roots(y, r):
    u = mp.acos(y) / 3
    return [1 + r * mp.cos(u + 2 * j * mp.pi / 3) for j in range(3)]


def spectral(y, r, g):
    h0 = heavy_roots(0, r)
    h1 = heavy_roots(y, r)
    # Subtract the spectra before multiplying by the physical heavy mass^4.
    return -g * mp.fsum(b*b*mp.log(b) - a*a*mp.log(a) for a,b in zip(h0,h1)) / (64*mp.pi**2)


def resolvent(y, r, g):
    det_slope = r**3/4
    def scaled_integrand(t):
        p = (t+1)**3 - 3*r*r*(t+1)/4
        z = det_slope*y / p
        return t*det_slope/p * (mp.log1p(z)/z if z else 1)
    # Integrate after dividing out y, so relative accuracy persists far below 10^-50.
    return -g/(32*mp.pi**2) * mp.quad(scaled_integrand, [0,1,mp.inf])


def invert(phi, r, g, slope):
    if not phi:
        return mp.mpf(0)
    y = phi/slope
    for _ in range(3):
        y -= (spectral(y,r,g)-phi)/mp.diff(lambda z: spectral(z,r,g),y)
    assert abs(y)<mp.mpf(CFG["y_limit"])
    return y


def main():
    mp.mp.dps = CFG["digits"]
    m=Phase("inverted")
    s=m.match(m.cos,g=2)
    r=mp.mpf(CFG["r"]);g=CFG["g"]
    slope=resolvent(mp.mpf(0),r,g)
    lower=g*r**3/(256*mp.pi**2*(1+r))
    upper=g*r**3/(256*mp.pi**2*(1-r))
    assert lower < -slope < upper
    endpoint_room = min(abs(spectral(mp.mpf(y),r,g)) for y in ("-.5",".5"))
    scales={}
    sstr=lambda z:mp.nstr(z,22)
    for label in CFG["mass_scales_eV"]:
        scale=mp.mpf(label)
        rows=[];maxerr=mp.mpf(0)
        for x in sorted(set([-1.,-.5,0.,.5,1.,m.cos])):
            light=mp.mpf(str(m.gap(x,s,g=2,xref=m.cos)))
            for alpha in CFG["relative_multipliers"]:
                target=(alpha-1)*light
                assert abs(target)<scale**4*endpoint_room
                y=invert(target/scale**4,r,g,slope)
                roots=heavy_roots(y,r);zeros=heavy_roots(0,r)
                delta=[mp.sqrt(v/z)-1 for v,z in zip(roots,zeros)]
                integrated=scale**4*y*resolvent(y,r,g)
                err=abs(integrated-target)/mp.mpf(str(reference()))
                maxerr=max(maxerr,err)
                assert err<mp.mpf("1e-35")
                assert abs(sum(roots)-sum(zeros))<mp.mpf("1e-95")
                assert abs(sum(z*z for z in roots)-sum(z*z for z in zeros))<mp.mpf("1e-95")
                rows.append(dict(x=x,alpha=alpha,light_eV4=float(light),y=sstr(y),
                                 max_abs_fractional_mass_drift=sstr(max(map(abs,delta))),
                                 individual_fractional_drifts=list(map(sstr,delta)),
                                 hidden_eV4=sstr(integrated),total_relative_eV4=sstr(light+integrated)))
        cal=next(v for v in rows if v["x"]==1 and v["alpha"]==0)
        scales[label]=dict(room_eV4=sstr(endpoint_room*scale**4),max_integral_residual_in_reference_units=sstr(maxerr),
                           cancel_reference=cal,trajectory=rows)
        print("HIDDEN",label,cal["y"],cal["max_abs_fractional_mass_drift"],sstr(maxerr),flush=True)
    # Independent full 6x6 Takagi check at a moderate mass for double precision.
    err=0.; mixerr=0.; determinant_err=0.
    for t in np.linspace(-np.pi,np.pi,33):
        lam,u=np.linalg.eigh(m.A(t,s))
        masses=np.sqrt(lam); x=np.cos(t)
        light=mp.mpf(str(m.gap(x,s,g=2,xref=m.cos)))
        y=invert(-light,r,g,slope)
        H=np.sqrt(np.array(heavy_roots(y,r),dtype=float))
        d=np.sqrt(masses*H)
        B=np.block([[np.zeros((3,3),complex),u@np.diag(d)],[(u@np.diag(d)).T,np.diag(H-masses)]])
        U,full,_=np.linalg.svd(B)
        order=np.argsort(full);full=full[order];U=U[:,order]
        physical=np.sort(np.r_[masses,H])
        err=max(err,float(np.max(abs(full-physical))))
        probs=np.sort(np.sum(abs(U[:3,:3])**2,axis=0))
        mixerr=max(mixerr,float(np.max(abs(probs-np.sort(H/(H+masses))))))
        for q in (.001,.15,1.,25.):
            sign,value=np.linalg.slogdet(q*np.eye(6)+B@B.conj().T)
            determinant_err=max(determinant_err, abs(float(value)-float(np.sum(np.log(q+physical**2)))))
    assert max(err,mixerr,determinant_err)<8e-12
    h0=heavy_roots(0,r)
    h_geV=[float(1e9*mp.sqrt(z)) for z in h0]
    active=m.eigen(m.theta,s)**.5
    leakage=max(float(m0/(m0+h)) for m0,h in zip(active,h_geV))
    # A negative multiplier reverses the ordering; a common minimum is then no longer the reference x=1.
    save("heavy",dict(method="spectral cubic inverse checked against independent positive Euclidean momentum integral",lab_x=m.cos,
          lab_theta_rad=m.theta,lightest_eV=float(np.sqrt(s)),reference_eV4=reference(),slope_dimensionless=sstr(slope),
          slope_magnitude_bounds=list(map(sstr,[lower,upper])),six_state_max_mass_error_eV=err,
          six_state_active_probability_error=mixerr,six_state_log_determinant_error=determinant_err,
          max_sterile_probability_at_1GeV=leakage,scales=scales))


if __name__=="__main__":
    main()
