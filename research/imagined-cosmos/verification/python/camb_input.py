"""Generate a standard linear spectrum to supply the common early matter amplitudes."""
import json
from math import exp
from pathlib import Path
import numpy as np
import camb
from transient_response import CFG,BASE

p=CFG["planck"]
h=CFG["background"]["H0_km_s_Mpc"]/100
om=CFG["background"]["omega_m"]
obh2=.02237
par=camb.CAMBparams()
par.set_cosmology(H0=100*h,ombh2=obh2,omch2=om*h*h-obh2,mnu=0,omk=0,tau=.0544)
par.InitPower.set_params(As=exp(p["ln_1e10_As"])*1e-10,ns=p["n_s"],pivot_scalar=p["k_pivot_Mpc"])
par.set_matter_power(redshifts=[30.,0.],kmax=18,nonlinear=False,silent=True)
par.Want_CMB=False;par.WantCls=False;par.DoLensing=False
r=camb.get_results(par)
k,z,pk=r.get_matter_power_spectrum(minkh=1e-5,maxkh=20,npoints=550)
z=np.array(z)
rows={float(zz):pp for zz,pp in zip(z,pk)}
raw=BASE/"inputs/transient-camb-spectrum.npz"
np.savez_compressed(raw,k_h_Mpc=k,P30=rows[30.],P0=rows[0.])
print(json.dumps(dict(version=camb.__version__,nodes=len(k),range_h_Mpc=[float(k[0]),float(k[-1])],
 H0=100*h,omega_b_h2=obh2,omega_c_h2=om*h*h-obh2,massive_neutrinos=0,As=exp(p["ln_1e10_As"])*1e-10,ns=p["n_s"],
 sigma8_camb=list(map(float,r.get_sigma8())),P_units="(Mpc/h)^3",source="https://doi.org/10.1086/309179"),indent=2))
