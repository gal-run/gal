"""Extract synchronous-comoving material and both Bardeen potentials on the light cone."""
from pathlib import Path
import argparse,json,os,re,shutil,tempfile
import numpy as np
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline
from primordial_runs import conf,run
V=Path(__file__).resolve().parents[1]
def read_grid(path):
    with path.open('rb') as f:
        n=int(np.fromfile(f,'=i4',1)[0]);k=np.fromfile(f,'=f8',n);rows=np.fromfile(f,'=f8').reshape(-1,2+3*n)
    return k,rows[:,0],rows[:,1],*(rows[:,2+i*n:2+(i+1)*n] for i in range(3))
def generate(vendor,archive,name,dense=False):
    archive=archive.resolve();archive.mkdir(parents=True,exist_ok=True)
    dest=archive/(name+('-fine' if dense else '')+'.npz')
    with tempfile.TemporaryDirectory(dir=archive) as tmp:
        folder=Path(tmp);root=folder/name;mode=name.split('-')[0];c=conf(root,mode)
        if '-' in name:
            start={'early':.01,'earlier':.001}[name.split('-')[1]]
            c.update({'start_small_k_at_tau_c_over_tau_h':.0015*start,
                'start_large_k_at_tau_h_over_tau_k':.07*start})
        c.update({'z_pk':'31,0','P_k_max_h/Mpc':1.33,'output':'mPk,dTk','write thermodynamics':'yes',
            'lensing':'no','k_per_decade_for_pk':120 if dense else 72,'k_per_decade_for_bao':180 if dense else 110})
        if mode=='cold' and '-' in name:
            # NDF's Jacobian is singular for this early, nearly pressureless limit.
            # CLASS enum rk=0. Keep the action, starting surface and stability tests.
            c['evolver']=0
        if dense:c.update({'perturbations_sampling_stepsize':.0125,'tol_perturbations_integration':1e-6})
        zr=np.expm1(np.linspace(0,np.log(31),16001))
        chi=cumulative_trapezoid(1/np.sqrt(.3*(1+zr)**3+.7),zr,initial=0)
        z=np.interp(np.linspace(0,chi[-1],1201 if dense else 761),chi,zr)
        z=np.unique(np.r_[z,0,.01,.105,.195,.3,.09,.21,.6,.1,.4,.5,.7,1,2,3,5,8,10,15,20,30])
        # The last log-spaced point can differ from 30 by one machine unit.
        z=z[np.r_[True,np.diff(z)>1e-10]]
        mesh=folder/'redshifts';np.savetxt(mesh,z,fmt='%.16g')
        os.environ['COSMOS_ISW_REDSHIFTS']=str(mesh)
        run(vendor,root,c)
        k,zout,tau,phi,psi,delta=read_grid(next(folder.glob('*weyl-grid.bin')))
        np.testing.assert_allclose(zout,z,rtol=2.e-14);x=tau[0]-tau;assert np.all(np.diff(x)>0) and np.all(np.diff(k)>0)
        W=phi+psi
        # Derivatives taken in float64 before archiving. W is phi+psi, with no factor 1/2.
        dW=CubicSpline(x,W,axis=0)(x,1)
        therm=next(folder.glob('*thermodynamics.dat'))
        with therm.open() as f:
            for line in f:
                if not line.startswith('#'):break
                labels=line
        names=re.findall(r'\d+:([^\s]+)',labels);table=np.loadtxt(therm)
        zi=names.index('z');exp_i=next(i for i,n in enumerate(names) if 'exp(-kappa)' in n)
        order=np.argsort(table[:,zi]);trans=np.interp(z,table[order,zi],table[order,exp_i])
        def store(A):return np.asarray(A,'<f4')
        ini=root.with_suffix('.ini').read_text().replace(str(root),'RUN').replace(str(folder),'RUN')
        numeric=max(np.max(abs(A-store(A)))/max(np.max(abs(A)),1e-40) for A in (W,dW,delta))
        assert numeric<1e-7 and .85<min(trans)<=max(trans)<1.000001
        np.savez_compressed(dest,k=k,z=z,chi=x,transmission=trans,weyl=store(W),dweyl_dchi=store(dW),
            delta_m=store(delta),configuration=ini,packing_error=numeric)
        print(name,len(z),len(k),[round(k[0],8),round(k[-1],6)],float(numeric),dest.stat().st_size,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('vendor',type=Path);a.add_argument('archive',type=Path)
    a.add_argument('model',nargs='+');a.add_argument('--fine',action='store_true');o=a.parse_args()
    for name in o.model:generate(o.vendor,o.archive,name,o.fine)
