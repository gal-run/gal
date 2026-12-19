"""Match three acoustic/background invariants with one massive neutrino in both universes."""
from pathlib import Path
import argparse,json,tempfile
import numpy as np
from scipy.optimize import root
from clock_native import V,runstats
from cone_modes import config
import cone_cmb
def mass_patch(vendor):
    p=vendor/'gravity_smg/gravity_models_smg.c';s=p.read_text()
    old='  const double mg=g0/(a*a*a), rad=(pba->Omega0_g+pba->Omega0_ur)/(a*a*a*a);'
    if 'double u_pressure=' not in s:
        assert s.count(old)==1
        s=s.replace(old,r'''  const double mg=g0/(a*a*a);
  double rad=(pba->Omega0_g+pba->Omega0_ur)/(a*a*a*a);
  double u_pressure=rad/3.;
  for(int n=0;n<pba->N_ncdm;n++){
    double rho,p;
    background_ncdm_momenta(pba->q_ncdm_bg[n],pba->w_ncdm_bg[n],pba->q_size_ncdm_bg[n],
                            pba->M_ncdm[n],pba->factor_ncdm[n],1/a-1,NULL,&rho,&p,NULL,NULL);
    rad+=rho/(pba->H0*pba->H0);u_pressure+=p/(pba->H0*pba->H0);
  }''')
        s=s.replace('correction*(1.0/3.0-fraction)','correction*(u_pressure/rad-fraction)')
        p.write_text(s)
    p=vendor/'gravity_smg/perturbations_smg.c';s=p.read_text();old='      const double r0=(pba->Omega0_g+pba->Omega0_ur)/L;'
    if 'clock_initial_radiation' not in s:
        assert s.count(old)==1;s=s.replace(old,r'''      double clock_initial_radiation=pba->Omega0_g+pba->Omega0_ur;
      for(int n=0;n<pba->N_ncdm;n++){
        double rho;
        background_ncdm_momenta(pba->q_ncdm_bg[n],pba->w_ncdm_bg[n],pba->q_size_ncdm_bg[n],0.,
                                pba->factor_ncdm[n],0.,NULL,&rho,NULL,NULL,NULL);
        clock_initial_radiation+=rho/(pba->H0*pba->H0);
      }
      const double r0=clock_initial_radiation/L;''');p.write_text(s)
def parameters(v):
    h,wb,wc=v
    return {'h':float(h),'Omega_b':float(wb/h**2),'Omega_cdm':float(wc/h**2),'N_ur':2.0328,'N_ncdm':1,'m_ncdm':.06,
            'YHe':.245,'n_s':.9649,'A_s':2.1e-9,'tau_reio':.0544}
def match(vendor):
    with tempfile.TemporaryDirectory() as n:
        tmp=Path(n);p0=parameters([.6736,.02237,.1200]);ref=runstats(vendor,tmp,'reference',p0)
        compare=lambda a:np.log([a[k] for k in ('theta','Rb','zeq')])
        y=compare(ref);out={'reference':dict(params=p0,stats=ref)}
        for model in ('regular','bridge','cold'):
            def residual(x):return compare(runstats(vendor,tmp,model,parameters(x)))-y
            initial=[.6736,.02237,(.02237+.12)*.7-.02237]
            sol=root(residual,initial,tol=2e-9);z=parameters(sol.x);s=runstats(vendor,tmp,model,z)
            err=float(max(abs(compare(s)-y)));assert err<2e-7,(model,sol.message,err)
            out[model]=dict(params=z,stats=s,relative_diffusion=s['theta_diff']/ref['theta_diff']-1,match_error=err,evaluations=sol.nfev)
            print('ACOUSTIC',model,z['h'],z['Omega_b']*z['h']**2,z['Omega_cdm']*z['h']**2,err,out[model]['relative_diffusion'],flush=True)
    (V/'results/clock-acoustic.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
def project(vendor):
    data=json.loads((V/'results/clock-acoustic.json').read_text());original=cone_cmb.config;dest=V/'inputs/clock-acoustic';dest.mkdir(exist_ok=True)
    for model,charge in [('regular','pure'),('bridge','bridgepure'),('cold','coldpure')]:
        for m in (model,charge):
            def conf(root,name):
                c=config(root,name);c.update(data[model]['params']);return c
            cone_cmb.config=conf;cone_cmb.generate(vendor,dest,m)
    cone_cmb.config=original
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mode',choices=['patch','match','transfer']);a.add_argument('vendor',type=Path);q=a.parse_args()
    dict(patch=mass_patch,match=match,transfer=project)[q.mode](q.vendor)
