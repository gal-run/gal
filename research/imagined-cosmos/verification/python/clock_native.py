"""Opt-in export of untransformed synchronous scalar-clock variables and acoustic rulers."""
from pathlib import Path
import argparse,os,json,tempfile
import numpy as np
from cone_modes import config
from primordial_runs import run
V=Path(__file__).resolve().parents[1]
FIELDS='vx vxp hprime eta etaprime dc db dg dur tg tb tur dm phi psi'.split()
BACKGROUND='H Hprime braiding kineticity cs2 D rg rur rb rc rs ps'.split()
KEYS='zstar theta Rb zeq theta_diff rs rd da H0 L s eps j0'.split()
BODY=r'''
  if (getenv("COSMOS_CLOCK_STATS") || getenv("COSMOS_CLOCK_Z")) {
    double *bg;int last=0;
    class_alloc(bg,sizeof(double)*pba->bg_size,pop->error_message);
    double L=pba->has_smg?pba->parameters_smg[0]:pba->Omega0_lambda;
    double s=pba->has_smg?pba->parameters_2_smg[5]:0.;
    double eps=pba->has_smg?2*(s-pba->parameters_2_smg[6]):0.;
    double zlo=500,zhi=10000;
    for(int i=0;i<55;i++){
      double z=(zlo+zhi)/2;
      class_call(background_at_z(pba,z,long_info,inter_normal,&last,bg),pba->error_message,pop->error_message);
      double rad=bg[pba->index_bg_rho_g]+(pba->has_ur?bg[pba->index_bg_rho_ur]:0.);
      double mat=bg[pba->index_bg_rho_b]+(pba->has_cdm?bg[pba->index_bg_rho_cdm]:0.);
      for(int q=0;q<pba->N_ncdm;q++){double p=bg[pba->index_bg_p_ncdm1+q];rad+=3*p;mat+=bg[pba->index_bg_rho_ncdm1+q]-3*p;}
      if(pba->has_smg){double v=L*pba->H0*pba->H0,p=bg[pba->index_bg_p_smg]+v;rad+=3*p;mat+=bg[pba->index_bg_rho_smg]-v-3*p;}
      if(mat>rad)zlo=z;else zhi=z;
    }
    double zr=pth->z_rec,dist=pth->da_rec*(1+zr);
    class_call(background_at_z(pba,zr,long_info,inter_normal,&last,bg),pba->error_message,pop->error_message);
    printf("CLOCK_STATS %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n",
      zr,pth->rs_rec/dist,.75*bg[pba->index_bg_rho_b]/bg[pba->index_bg_rho_g],(zlo+zhi)/2,
      pth->rd_rec/dist,pth->rs_rec,pth->rd_rec,dist,pba->H0,L,s,eps,(pba->Omega0_b+pba->Omega0_cdm)/((1-s)*L));
    const char *zp=getenv("COSMOS_CLOCK_Z");
    if(zp){
      FILE *zs=fopen(zp,"r"),*out=fopen(getenv("COSMOS_CLOCK_GRID"),"wb");
      class_test(zs==NULL || out==NULL,pop->error_message,"Missing clock-grid file");
      int md=ppt->index_md_scalars,n=ppt->k_size[md],types[15]={ppt->index_tp_x_smg,ppt->index_tp_x_prime_smg,ppt->index_tp_h_prime,ppt->index_tp_eta,ppt->index_tp_eta_prime,ppt->index_tp_delta_cdm,ppt->index_tp_delta_b,ppt->index_tp_delta_g,ppt->index_tp_delta_ur,ppt->index_tp_theta_g,ppt->index_tp_theta_b,ppt->index_tp_theta_ur,ppt->index_tp_delta_m,ppt->index_tp_phi,ppt->index_tp_psi};
      class_test(!ppt->has_source_h_prime || !ppt->has_source_delta_cdm || !ppt->has_source_theta_ur || (pba->has_smg && (!ppt->has_source_x_smg || !ppt->has_source_x_prime_smg)),pop->error_message,"Clock sources missing");
      class_test(fwrite(&n,sizeof(int),1,out)!=1 || fwrite(ppt->k[md],sizeof(double),n,out)!=(size_t)n,pop->error_message,"Short header");
      double z,tau,*row;class_alloc(row,sizeof(double)*n,pop->error_message);
      while(fscanf(zs,"%lf",&z)==1){
        if(z<0)z=zr;
        class_call(background_tau_of_z(pba,z,&tau),pba->error_message,pop->error_message);
        class_call(background_at_z(pba,z,long_info,inter_normal,&last,bg),pba->error_message,pop->error_message);
        double vals[14]={z,tau,bg[pba->index_bg_H],bg[pba->index_bg_H_prime],
          pba->has_smg?bg[pba->index_bg_braiding_smg]:0,pba->has_smg?bg[pba->index_bg_kineticity_smg]:0,
          pba->has_smg?bg[pba->index_bg_cs2_smg]:0,pba->has_smg?bg[pba->index_bg_kinetic_D_smg]:0,
          bg[pba->index_bg_rho_g],bg[pba->index_bg_rho_ur],bg[pba->index_bg_rho_b],bg[pba->index_bg_rho_cdm],
          pba->has_smg?bg[pba->index_bg_rho_smg]:0,pba->has_smg?bg[pba->index_bg_p_smg]:0};
        class_test(fwrite(vals,sizeof(double),14,out)!=14,pop->error_message,"Background grid write");
        for(int j=0;j<15;j++){
          if(j<2 && !pba->has_smg)memset(row,0,n*sizeof(double));
          else class_call(perturbations_sources_at_tau(ppt,md,0,types[j],tau,row),ppt->error_message,pop->error_message);
          class_test(fwrite(row,sizeof(double),n,out)!=(size_t)n,pop->error_message,"Clock transfer write");
        }
      }
      free(row);fclose(zs);class_test(fclose(out)!=0,pop->error_message,"Incomplete clock grid");
    }
    free(bg);
  }
'''
def patch(vendor):
    f=vendor/'source/output.c';s=f.read_text();mark='  /** - check that we really want to output at least one file */'
    if 'COSMOS_CLOCK_STATS' in s:return
    assert s.count(mark)==1;f.write_text(s.replace(mark,BODY+'\n'+mark))
def stats(root):
    txt=root.with_suffix('.log').read_text();line=next(x for x in txt.splitlines() if x.startswith('CLOCK_STATS '))
    vals=list(map(float,line.split()[1:]));assert len(vals)==len(KEYS)
    return dict(zip(KEYS,vals))
def runstats(vendor,folder,name,extra):
    root=folder/'calibration';c=config(root,'gr' if name=='reference' else name)
    c.update(extra);c.update({'output':'','write background':'no','write thermodynamics':'no','lensing':'no','compute_damping_scale':'yes'})
    # Fast thermodynamics without perturbations. Keep output enabled for initialized structures.
    c.update({'write thermodynamics':'yes'})
    os.environ['COSMOS_CLOCK_STATS']='1';run(vendor,root,c);return stats(root)
def generate(vendor,name,mesh='usual',override=None,destination=None):
    dest=destination or V/'inputs/clock-grids';dest.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest) as directory:
        tmp=Path(directory).resolve();root=tmp/name;c=config(root,name)
        c.update({'output':'mPk,dTk,vTk','P_k_max_h/Mpc':.7,'z_pk':'3500,0','write background':'no','compute_damping_scale':'yes',
            'lensing':'no','matter_source_in_current_gauge':'yes','get_perturbations_in_current_gauge':'yes','extra_metric_transfer_functions':'yes',
            'start_small_k_at_tau_c_over_tau_h':.000015,'start_large_k_at_tau_h_over_tau_k':.0007,'k_per_decade_for_pk':85,'k_per_decade_for_bao':110})
        if mesh in ('fine','earlier'):c.update({'start_small_k_at_tau_c_over_tau_h':.0000015,'start_large_k_at_tau_h_over_tau_k':.00007})
        if mesh=='fine':c.update({'perturbations_sampling_stepsize':.0125,'tol_perturbations_integration':7e-7,'k_per_decade_for_pk':155,'k_per_decade_for_bao':190})
        if name.startswith('cold'):c['evolver']=0
        if override:c.update(override)
        z=np.unique(np.r_[0.,.55,1.5,10.,100.,np.expm1(np.linspace(0,np.log(3001.),121)),-1.])
        f=tmp/'redshifts';np.savetxt(f,z,fmt='%.17g');binary=tmp/'clock.bin'
        os.environ['COSMOS_CLOCK_Z']=str(f);os.environ['COSMOS_CLOCK_GRID']=str(binary)
        try:run(vendor,root,c)
        finally:
            os.environ.pop('COSMOS_CLOCK_Z');os.environ.pop('COSMOS_CLOCK_GRID')
        st=stats(root)
        with binary.open('rb') as stream:
            n=int(np.fromfile(stream,'=i4',1)[0]);k=np.fromfile(stream,'=f8',n);raw=np.fromfile(stream,'=f8').reshape(-1,14+n*15)
        order=np.argsort(raw[:,0]);raw=raw[order];v=raw[:,14:].reshape(-1,15,n);assert np.all(np.isfinite(raw))
        target=dest/(name+'-'+mesh+'.npz');np.savez_compressed(target,k=k,z=raw[:,0],tau=raw[:,1],background=raw[:,2:14],fields=v,
            field_names=FIELDS,bg_names=BACKGROUND,stats=json.dumps(st),ini=root.with_suffix('.ini').read_text().replace(str(root),'RUN'))
        print('GRID',name,mesh,len(k),len(z),st['zstar'],st['zeq'],target.stat().st_size,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action');a.add_argument('vendor',type=Path);a.add_argument('names',nargs='*');a.add_argument('--mesh',default='usual')
    q=a.parse_args()
    if q.action=='patch':patch(q.vendor)
    else:
        for name in q.names:generate(q.vendor,name,q.mesh)
