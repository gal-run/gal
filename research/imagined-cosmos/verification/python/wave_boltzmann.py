"""Run the pinned synchronous-gauge Einstein–Boltzmann solver for both universes."""
from pathlib import Path
import argparse,os,subprocess

REDS=[0.,.22,.316,.41,.44,.55,.555,.56,.60,.73,.78,1.,2.334,5.,15.,50.,1000.]
def configuration(root,mode,tight=False,pilot=False):
    base={'root':str(root)+'_','h':.7,'Omega_b':.05,'Omega_cdm':.25 if mode=='gr' else .16,
          'T_cmb':2.7255,'N_ur':3.044,'YHe':.245,'A_s':2.1e-9,'n_s':.965,'k_pivot':.05,'tau_reio':.054,
          'output':'mPk,dTk,vTk' if pilot else 'mPk,dTk,vTk,tCl,pCl,lCl',
          'P_k_max_h/Mpc':.21 if pilot else 1.16,'z_pk':'.555,0.' if pilot else ','.join(map(str,REDS[::-1])),
          'extra_metric_transfer_functions':'yes','overwrite_root':'yes','headers':'yes','write background':'yes','write thermodynamics':'yes','gauge':'synchronous',
          'background_verbose':1,'perturbations_verbose':1,'thermodynamics_verbose':1}
    if not pilot:base.update({'l_max_scalars':1000,'lensing':'yes'})
    if mode!='gr':
        base.update({'Omega_Lambda':0,'Omega_fld':0,'Omega_smg':-1,'gravity_model':'charged_dust',
                     'parameters_smg':'0,0,0,0,1,0.30,0.25','expansion_model':'lcdm','expansion_smg':.7,
                     'pert_initial_conditions_smg':mode,'method_qs_smg':'fully_dynamic','output_background_smg':1,
                     'skip_stability_tests_smg':'no','kineticity_safe_smg':0})
    if tight:base.update({'perturbations_sampling_stepsize':.025,'tol_perturbations_integration':3e-6,'background_Nloga':10000})
    return base

def run(source,output,mode,tight=False,pilot=False):
    tag=mode+('-fine' if tight else '')+('-pilot' if pilot else '')
    output.mkdir(exist_ok=True,parents=True);root=output/tag;conf=configuration(root,mode,tight,pilot)
    inp=output/(tag+'.ini');inp.write_text('\n'.join(str(k)+' = '+str(v) for k,v in conf.items())+'\n')
    log=output/(tag+'.log')
    with log.open('w') as stream:
        proc=subprocess.run([str(source/'class'),str(inp)],cwd=source,stdout=stream,stderr=subprocess.STDOUT,
                            env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'))
    spectra=sorted(output.glob(tag+'__z*_pk.dat'))
    if proc.returncode or not spectra:
        raise RuntimeError(tag+' exit '+str(proc.returncode)+'\n'+log.read_text()[-2600:])
    print('BOLTZMANN',tag,len(spectra),spectra[-1].stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('mode')
    p.add_argument('--pilot',action='store_true');p.add_argument('--tight',action='store_true')
    a=p.parse_args();run(a.source,a.output,a.mode,a.tight,a.pilot)
