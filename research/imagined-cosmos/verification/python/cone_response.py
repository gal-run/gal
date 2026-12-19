"""Project a smoothed late-time potential change on the observer's microwave sky."""
from hashlib import sha256
import gzip
from io import BytesIO
import json
import numpy as np
from scipy.integrate import cumulative_simpson,simpson
from scipy.special import spherical_jn
from transient_response import BASE,CFG,background
from clock_spatial import clock_solution

URL="https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/COM_PowerSpect_CMB-TT-full_R3.01.txt"
K=np.geomspace(.025,170,190)
ZMAX=.003
T0=2.7255e6  # microkelvin; conventional CMB monopole
def transfer(d,n):
    z=np.linspace(0,ZMAX,n)
    states=clock_solution(d,K,z[::-1])[::-1]
    h=np.array([background(zz,d).H for zz in z])
    chi=cumulative_simpson(1/h,x=z,initial=0)
    phi=[];dot=[]
    for zz,y in zip(z,states):
        b=background(zz,d)
        k2=(K/b.a)**2
        pot=-(b.rho*y["D"]+b.f**2*y["Z"])/(2*k2)
        deriv=-b.H*pot+.5*(-(b.rho+b.f**2)*y["V"]*b.H/k2+b.f**2*y["T"])
        phi.append(pot);dot.append(deriv)
    phi=np.asarray(phi);dot=np.asarray(dot)
    out={}
    for ell in range(2,6):
        x=chi[:,None]*K
        j=spherical_jn(ell,x)
        direct=2*simpson(dot*j/((1+z)*h)[:,None],x=z,axis=0)
        boundary=phi[-1]*j[-1]-phi[0]*j[0]
        parts=2*(-boundary+simpson(phi*spherical_jn(ell,x,derivative=True)*K/h[:,None],x=z,axis=0))
        out[ell]=(direct,parts)
    return out

def run():
    path=BASE/"inputs/transient-planck-tt.txt.gz"
    raw=gzip.decompress(path.read_bytes())
    data=np.loadtxt(BytesIO(raw))
    assert data[0,0]==2 and data[:,0].max()>=2500 and data.shape[1]==4
    p=np.load(BASE/"inputs/transient-camb-spectrum.npz")
    k_h=K*100/CFG["c_km_s"]
    kp=p["k_h_Mpc"]
    early=np.interp(np.log(k_h),np.log(kp),np.log(p["P30"]))
    weight=np.exp(early)*k_h**3/(2*np.pi**2)*(1+30.)**2*np.exp(-(100*k_h)**2)
    estimates=[]
    for n in (193,385):
        a=transfer(0.,n);b=transfer(.0003,n);rows=[]
        for ell in range(2,6):
            delta=b[ell][0]-a[ell][0];delta_parts=b[ell][1]-a[ell][1]
            norm=lambda v:simpson(weight*v**2,x=np.log(K))
            power=2*ell*(ell+1)*T0*T0*norm(delta)
            check=np.sqrt(norm(delta_parts-delta)/norm(delta))
            assert check<1e-4,(ell,n,check)
            _,obs,lo,hi=data[data[:,0]==ell][0]
            cap=2*np.sqrt(obs*power)+power
            rows.append(dict(ell=ell,smoothed_late_difference_Dl_microK2=power,parts_fractional_rms_error=check,
                             observed_Dl_microK2=obs,observed_minus_error=lo,observed_plus_error=hi,
                             max_cross_plus_auto_at_measured_amplitude_microK2=cap,
                             fraction_of_smaller_reported_error=cap/min(lo,hi)))
        estimates.append(rows)
    conv=max(abs(a["smoothed_late_difference_Dl_microK2"]/b["smoothed_late_difference_Dl_microK2"]-1) for a,b in zip(*estimates))
    assert conv<1e-4
    return dict(redshift_ceiling=ZMAX,smoothing_radius_hinv_Mpc=100,models=[0,.0003],
                temperature_microK=T0,rows=estimates[-1],radial_doubling_fraction=conv,
                upstream=URL,sha256=sha256(raw).hexdigest(),bytes=len(raw),upstream_rows=len(data),
                scope="Same primordial phases, late smoothed ISW difference only. Measured TT is a comparison amplitude; this is not a joint CMB likelihood.")
if __name__=="__main__":
    print(json.dumps(run(),indent=2))
