"""An annular lensing / velocity benchmark for lower-redshift structure."""
import json
from pathlib import Path
from math import exp
import numpy as np
import camb
from scipy.special import jv
from scipy.integrate import simpson
from octic_perturbations import history, C_LIGHT

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/"inputs/octic-fluid.json").read_text())
OBS=json.loads((ROOT/"inputs/octic-rcslens.json").read_text())
ZS=[.57,.32,.067]; RS=[10.,15.,20.,30.,40.,50.]
H=CFG["benchmark"]["H0"]/100
def test(cs):
    fit=CFG["benchmark"];frac=fit["octic_fraction_today"]
    p=camb.CAMBparams();p.WantCls=False
    p.set_cosmology(H0=100*H,ombh2=fit["omega_b"],omch2=fit["omega_bc"]-fit["omega_b"],mnu=0,nnu=3.044,tau=CFG["tau"])
    p.InitPower.set_params(As=1e-10*exp(CFG["ln_1e10_As"]),ns=CFG["n_s"])
    de=camb.dark_energy.DarkEnergyFluid();de.cs2=cs;a=np.geomspace(1e-5,1,3600);x=frac*a**3
    de.set_w_a_table(a,-1+1e-8+x/(1-x));p.DarkEnergy=de
    p.set_matter_power(redshifts=ZS,kmax=12.,nonlinear=False,silent=True)
    p.set_accuracy(AccuracyBoost=1.2);r=camb.get_results(p)
    def pk(v):return r.get_matter_power_interpolator(nonlinear=False,var1=v,var2="delta_nonu",hubble_units=False,k_hunit=False,log_interp=False)
    matter,weyl,velocity=[pk(v) for v in ["delta_nonu","Weyl","v_newtonian_cdm"]]
    f8=r.get_fsigma8()/r.get_sigma8();rows=[]
    for iz,z in enumerate(ZS):
        factor=-2/(3*(100*H/C_LIGHT)**2*(1+z))
        # At k=.03 Mpc^-1 cross-check the bias-free ratio against the independent
        # Newtonian-gauge Einstein, dust and scalar evolution.
        kref=.03
        camb_ratio=float(factor*weyl.P(z,kref)/velocity.P(z,kref))
        independent=history(kref,cs,np.array([z]),60)[0]
        ode_ratio=.30*(1+independent["source_excess"])/independent["velocity_growth"]
        assert abs(camb_ratio/ode_ratio-1)<.002,(z,cs,camb_ratio,ode_ratio)
        def projected(count,kmax):
            k=np.geomspace(1e-4,kmax,count)
            lk=np.log(k);P=matter.P(z,k);cross=weyl.P(z,k);v=velocity.P(z,k)
            out=[]
            for R in RS:
                filter_=jv(2,k*R/H)-(OBS["R0_hinv_Mpc"]/R)**2*jv(2,k*OBS["R0_hinv_Mpc"]/H)
                weight=k*k*filter_
                mass=simpson(weight*P,x=lk);pot=factor*simpson(weight*cross,x=lk)
                out.append([pot/(f8[iz]*mass),pot/simpson(weight*v,x=lk)])
            return np.array(out)
        nominal=projected(4097,8.);high=projected(8193,11.);mesh=projected(8193,8.)
        rows.append(dict(z=z,f8=float(f8[iz]),point_EG_CAMB=camb_ratio,point_EG_ODE=ode_ratio,
            annular_EG_f8=nominal[:,0].tolist(),annular_EG_matched_velocity=nominal[:,1].tolist(),
            high_k=high[:,0].tolist(),grid_max_abs=float(np.max(abs(mesh-nominal)))))
    return rows
def run():
    can,cold=test(1.),test(1e-6);out=[]
    for a,b in zip(can,cold):
        z=a["z"];sep=np.array(b["annular_EG_f8"])-a["annular_EG_f8"]
        observation=next((r for r in OBS["observed"] if r["z"]==z),None)
        high=np.array(b["high_k"])-a["high_k"]
        out.append(dict(z=z,canonical=a,cold=b,delta=sep.tolist(),out_to_11_Mpc_inv_change=max(abs(high-sep)),
            precision_for_3sigma=(abs(sep)/3).tolist(),observed=observation,
            largest_difference_as_fraction_of_published_error=(float(max(abs(sep))/observation["sigma"]) if observation else None)))
    return dict(R_hinv_Mpc=RS,R0_hinv_Mpc=OBS["R0_hinv_Mpc"],rows=out,
                assumptions="Linear power, constant deterministic bias, thin redshift, infinite projection, f8 used for beta times bias. No joint observational likelihood or survey window reconstruction.")
if __name__=="__main__":print(json.dumps(run(),indent=2))
