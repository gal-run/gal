"""Export native temperature, polarization and lensing transfer functions for each independent mode."""
from pathlib import Path
import argparse,os,tempfile
import numpy as np
from cone_modes import config
from primordial_runs import run
V=Path(__file__).resolve().parents[1]
def patch(vendor):
    path=vendor/'source/harmonic.c';s=path.read_text();target='  /** - allocate pointers to arrays where results will be stored */'
    if 'COSMOS_PRIMORDIAL_TRANSFER' in s:return
    assert s.count(target)==1
    body=r'''
  const char *export_file=getenv("COSMOS_PRIMORDIAL_TRANSFER");
  if (export_file) {
    int md=ppt->index_md_scalars, nl=ptr->l_size[md], nq=ptr->q_size;
    class_test(!ppt->has_cl_cmb_temperature || !ppt->has_cl_cmb_polarization || !ppt->has_cl_cmb_lensing_potential,
               phr->error_message,"Need T,E and phi in the angular transfer export");
    FILE *fp=fopen(export_file,"wb");
    class_test(fp==NULL,phr->error_message,"Cannot open angular transfer output");
    class_test(fwrite(&nl,sizeof(int),1,fp)!=1 || fwrite(&nq,sizeof(int),1,fp)!=1 ||
               fwrite(ptr->l,sizeof(int),nl,fp)!=(size_t)nl || fwrite(ptr->k[md],sizeof(double),nq,fp)!=(size_t)nq,
               phr->error_message,"Failed angular transfer header");
    double *row; class_alloc(row,sizeof(double)*nq,phr->error_message);
    for (int i=0;i<nl;i++) {
      for (int n=0;n<nq;n++) {
        row[n]=0;
        for (int t=0;t<3;t++){
          int id=t==0 ? ptr->index_tt_t0 : (t==1 ? ptr->index_tt_t1 : ptr->index_tt_t2);
          row[n]+=ptr->transfer[md][((size_t)id*nl+i)*nq+n];
        }
      }
      class_test(fwrite(row,sizeof(double),nq,fp)!=(size_t)nq,phr->error_message,"T transfer write");
      int src[2]={ptr->index_tt_e,ptr->index_tt_lcmb};
      for(int t=0;t<2;t++){
        class_test(fwrite(ptr->transfer[md]+((size_t)src[t]*nl+i)*nq,sizeof(double),nq,fp)!=(size_t)nq,
                   phr->error_message,"E or phi transfer write");
      }
    }
    free(row);class_test(fclose(fp),phr->error_message,"Incomplete angular transfer");
  }
'''
    path.write_text(s.replace(target,body+target))
def generate(vendor,dest,name,precision='normal',amplitude=None,full_limber=False):
    dest=dest.resolve();dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        root=Path(tmp)/name;c=config(root,'gr' if name=='reference' else name)
        c.update({'output':'tCl,pCl,lCl','lensing':'yes','z_pk':0,'l_max_scalars':2550,
            'l_linstep':15,'l_logstep':1.07,'P_k_max_h/Mpc':.2,'delta_l_max':450,
            'start_small_k_at_tau_c_over_tau_h':.000015,'start_large_k_at_tau_h_over_tau_k':.0007,
            'lensing_verbose':0,'harmonic_verbose':0,'accurate_lensing':1})
        if name.startswith('cold'):c['evolver']=0
        c['want_lcmb_full_limber']='yes' if full_limber else 'no'
        if name=='reference':
            h=.6736
            c.update({'h':h,'Omega_b':.02237/h**2,'Omega_cdm':.1200/h**2,'n_s':.9649,'tau_reio':.0544,
                      'A_s':2.1e-9,'N_ur':2.0328,'N_ncdm':1,'m_ncdm':.06})
        if precision=='fine':c.update({'l_linstep':9,'q_linstep':.30,'perturbations_sampling_stepsize':.017})
        if amplitude is not None:c['standalone_charge_smg']=float(amplitude)
        f=Path(tmp)/'angular.bin';os.environ['COSMOS_PRIMORDIAL_TRANSFER']=str(f)
        run(vendor,root,c)
        with f.open('rb') as st:
            nl,nq=np.fromfile(st,'=i4',2);ell=np.fromfile(st,'=i4',nl);k=np.fromfile(st,'=f8',nq)
            Y=np.fromfile(st,'=f8').reshape(nl,3,nq)
        unlensed=np.loadtxt(next(Path(tmp).glob('*__cl.dat')));lensed=np.loadtxt(next(Path(tmp).glob('*__cl_lensed.dat')))
        with next(Path(tmp).glob('*__cl.dat')).open() as st:
            heads=[x.strip() for x in st if x.startswith('#')][-1]
        destfile=dest/(name+('-'+precision if precision!='normal' else '')+'.npz')
        np.savez_compressed(destfile,ell=ell,k=k,transfer=Y.astype('<f4'),unlensed=unlensed,lensed=lensed,
              headings=heads,ini=root.with_suffix('.ini').read_text().replace(str(root),'RUN'))
        print('HARMONICS',name,ell.shape,k.shape,ell[-1],k[-1],heads,destfile.stat().st_size,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action');a.add_argument('vendor',type=Path);a.add_argument('modes',nargs='*');a.add_argument('--precision',default='normal');o=a.parse_args()
    if o.action=='patch':patch(o.vendor)
    else:
        for m in o.modes:generate(o.vendor,V/'inputs/cone-cmb',m,o.precision)
