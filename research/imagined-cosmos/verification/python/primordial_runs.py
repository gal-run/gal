"""Run the physics-selected radiation initial condition with the released survey kernels."""
from pathlib import Path
import argparse,json,os,re,subprocess
import numpy as np
from wave_boltzmann import configuration
V=Path(__file__).resolve().parents[1]
MODELS={'gr':('gr',.1,0.),'regular':('charge_regular',.1,0.),'external':('ext_field_attr',.1,0.),
        'zero':('zero',.1,0.),'photon':('single_clock',.1,0.),'cold':('charge_regular',2.e-8,0.),'bridge':('charge_regular',.002,0.),
        'correlated':('charge_regular',.1,.5),'anticorrelated':('charge_regular',.1,-.5)}
def run(vendor,root,c):
    root.parent.mkdir(parents=True,exist_ok=True);c['root']=str(root)+'_'
    ini=root.with_suffix('.ini');ini.write_text('\n'.join(str(k)+' = '+str(v) for k,v in c.items())+'\n')
    log=root.with_suffix('.log')
    with log.open('w') as f:r=subprocess.run(['stdbuf','-oL','-eL',str(vendor/'class'),str(ini)],cwd=vendor,
                stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
    if r.returncode:raise RuntimeError(root.name+' exit '+str(r.returncode)+' '+log.read_text()[-1900:])
    return root
def conf(root,name):
    mode,eps,ic=MODELS[name.split('-')[0]];c=configuration(root,mode,tight=True)
    c.update({'write background':'no','write thermodynamics':'no','perturbations_sampling_stepsize':.025,'tol_perturbations_integration':2e-6,
        'background_Nloga':10000,'k_step_sub':.035,'k_step_super':.001,'headers':'yes'})
    if name!='gr':
        c['parameters_smg']='0,0,0,0,1,0.30,'+repr(.30-eps/2)
        if mode=='charge_regular':c['primordial_charge_entropy_smg']=ic
    return c
def history(vendor,runs,model,start):
    root=runs/'modes'/(model+'-'+str(start));c=conf(root,model)
    c.update({'output':'mPk,dTk,vTk','P_k_max_h/Mpc':.10,'matter_source_in_current_gauge':'yes','get_perturbations_in_current_gauge':'yes','z_pk':'1000000,100000,10000,1000,.6,0','write background':'yes',
          'k_output_values':'.0007,.007,.035','start_small_k_at_tau_c_over_tau_h':.0015*start,
          'start_large_k_at_tau_h_over_tau_k':.07*start,'lensing':'no','write_perturbations':'yes'})
    return run(vendor,root,c)
def survey(vendor,runs,model,sample,kind='std'):
    meta=json.loads((V/'inputs/primordial-isw-bands.json').read_text())
    arr=np.load(V/'inputs/primordial-isw-native.npz')
    path=runs/(sample+'-selection.dat');selection=arr[sample+'_redshift']
    # Native smooth top-hats evaluate just beyond the selection file. Extend its edge values;
    # the independent full-sky calculation integrates the published sharp redshift interval.
    spacing=np.min(np.diff(selection[:,0]))
    left=np.arange(selection[0,0]-spacing,0,-spacing)[::-1]
    right=np.arange(selection[-1,0]+spacing,selection[-1,0]+.4+spacing,spacing)
    extra=np.column_stack((np.r_[0.,left],np.full(len(left)+1,selection[0,1]))) if selection[0,0]>0 else np.empty((0,2))
    selection=np.vstack((extra,selection,np.column_stack((right,np.full(len(right),selection[-1,1])))))
    np.savetxt(path,selection,fmt='%.14g')
    bins=[r for k,r in sorted(meta['bins'].items()) if r['survey']==sample]
    root=runs/'spectra'/(model+'-'+sample+'-'+kind);c=conf(root,model)
    c.update({'output':'tCl,nCl','number count contributions':'density','output_temperature_counts':1,
        'temperature_contributions':'lisw','early_late_isw_redshift':30,'lensing':'no','l_max_scalars':120,'l_max_lss':110,
        'selection':'tophat','selection_mean':','.join(str((r['zmin']+r['zmax'])/2) for r in bins),
        'selection_width':','.join(str((r['zmax']-r['zmin'])/2) for r in bins),
        'selection_bias':','.join('1' for r in bins),'non_diagonal':0,'dNdz_selection':str(path),
        'selection_tophat_edge':.025,'selection_sampling':65,'selection_sampling_bessel':9,
        'l_linstep':2,'l_logstep':1.025,'q_linstep':.16,'l_switch_limber_for_nc_local_over_z':1000,
        'k_max_tau0_over_l_max':3.2})
    if kind=='fine':c.update({'selection_tophat_edge':.0125,'selection_sampling':95,'selection_sampling_bessel':14,
                             'q_linstep':.08,'k_step_sub':.02,'k_step_super':.0006,'perturbations_sampling_stepsize':.0125,
                             'k_max_tau0_over_l_max':4.5})
    if kind=='matched':
        c.update({'output':'mPk,tCl,nCl','z_pk':'31,0','P_k_max_h/Mpc':1.35,
            'selection_tophat_edge':.0125,'selection_sampling':100,'selection_sampling_bessel':16,
            'q_linstep':.08,'k_step_sub':.014,'k_step_super':.0005,'k_per_decade_for_pk':120,
            'k_per_decade_for_bao':180,'perturbations_sampling_stepsize':.0125,
            'k_max_tau0_over_l_max':5.5})
        if model.endswith('-early'):
            c.update({'start_small_k_at_tau_c_over_tau_h':.000015,'start_large_k_at_tau_h_over_tau_k':.0007})
    # Galaxies very close to us require k beyond the extent of a CMB-only grid.
    return run(vendor,root,c)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('vendor',type=Path);p.add_argument('runs',type=Path);p.add_argument('mode')
    p.add_argument('kind',choices=['history','survey']);p.add_argument('arg');p.add_argument('--mesh',default='std')
    o=p.parse_args()
    if o.kind=='history':history(o.vendor,o.runs,o.mode,float(o.arg))
    else:survey(o.vendor,o.runs,o.mode,o.arg,o.mesh)
