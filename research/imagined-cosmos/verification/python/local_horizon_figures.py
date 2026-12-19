"""Publication figures for the covariant horizon and volume-preserving control."""
from pathlib import Path
import json,math,sys
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import numpy as np
V=Path(__file__).resolve().parents[1]
def read(k):return json.loads((V/'results'/('local-horizon-'+k+'.json')).read_text())
ink='#243c52';teal='#007770';rust='#ad4732';gold='#9a6a12';grey='#71818a'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'legend.fontsize':7,'svg.hashsalt':'horizon-material-20261129','axes.spines.top':False,'axes.spines.right':False})
def panels():return plt.subplots(1,2,figsize=(6.55,2.24),layout='constrained')
def save(f,d,n):
    p=d/('local-horizon-'+n+'.svg');f.savefig(p,metadata={'Date':None},bbox_inches='tight',pad_inches=.05)
    plt.close(f);p.write_text('\n'.join(l.rstrip() for l in p.read_text().splitlines())+'\n')
def main(d):
    fam=read('family');f,ax=panels();L=np.geomspace(.6,25,300)
    vals=1/(np.sqrt(1/3400)*L**2/3+L**3/18)
    ax[0].loglog(L,vals,color=teal);ax[0].scatter([q['L'] for q in fam['critical']],[q['late_H'] for q in fam['critical']],color=ink,s=16)
    ax[0].set(xlabel='Initial conformal span [matter time]',ylabel='Late H [inverse matter time]')
    early=fam['early']['early_H'];ax[1].loglog([q['z'] for q in early],[q['one_sigma_relative_H_for_three_sigma_fixed_inputs'] for q in early],'o-',color=rust,ms=4)
    ax[1].set(xlabel='Redshift of direct expansion measurement',ylabel='Required fractional error in H')
    save(f,d,'scale')
    sn=read('pantheon')['main'];ref=np.array(sn['lcdm']['bin_prediction']);z=np.array(sn['lcdm']['bin_z']);obs=np.array(sn['lcdm']['bin_obs'])
    f,ax=panels();ax[0].errorbar(z,obs-ref,yerr=sn['lcdm']['prediction_sd'],fmt='.',color=grey,lw=.8,label='Pantheon bins')
    ax[0].axhline(0,color=ink,lw=.9,label='Constant vacuum');ax[0].plot(z,np.array(sn['horizon']['bin_prediction'])-ref,color=teal,lw=1.5,label='Horizon')
    ax[0].set(xlabel='Validation redshift',ylabel='Offset from constant vacuum [mag]');ax[0].legend(frameon=False)
    for i,(k,label,clr) in enumerate([('horizon','Horizon',teal),('lcdm','Constant vacuum',ink)]):
        a,b,c=sn[k]['calibration_omega_q16_50_84'];ax[1].errorbar(b,i,xerr=[[b-a],[c-b]],fmt='o',ms=5,capsize=3,color=clr)
    ax[1].set(yticks=[0,1],yticklabels=['Horizon','Constant vacuum'],ylim=(-.65,1.65),xlabel='Matter fraction from calibration bins')
    save(f,d,'distance')
    focus=read('focus');q=next(row for row in focus['cases'] if row['c']==18 and row['orientation']==1 and row['initial_amplitude']==.001)
    f,ax=panels();c=np.linspace(6.06,30,380);ax[0].plot(c,1/(c/6-1),color=teal)
    ax[0].axvspan(75/8,30,alpha=.13,color=rust);ax[0].axvline(12,color=ink,ls='--',lw=.8);ax[0].axhline(1,color=ink,lw=.7)
    ax[0].set(xlabel='Dimensionless coupling c',ylabel='Absolute response relative to GR',ylim=(0,3.2));ax[0].text(16,2.7,'Oscillatory approach',color=rust,fontsize=7)
    s=np.array(q['trace']['s']);grad=np.array(q['trace']['grad']);keep=s<=5
    ax[1].plot(s[keep],grad[keep],color=ink);ax[1].fill_between(s[keep],0,grad[keep],where=grad[keep]<0,color=rust,alpha=.35)
    ax[1].axhline(0,color=grey,lw=.6);ax[1].set(xlabel='Logarithmic horizon clock s',ylabel='Scalar gradient × β / initial amplitude',yscale='symlog',ylim=(-28,28))
    save(f,d,'focus')
    shear=read('shear');e=shear['electroweak'];f,ax=panels();delta=np.geomspace(1e-40,1,200)
    X=e['required_c']*e['target_H_eV']**2/3
    ax[0].loglog(delta,np.sqrt(2*X*delta),color=teal)
    ax[0].axhline(e['LVK_90pct_eV'],color=rust,ls='--',label='GWTC-3 constant-mass bound');ax[0].legend(frameon=False)
    ax[0].set(xlabel='Fractional displacement of β/c from 4',ylabel='Tensor mass [eV]')
    sub=[r for r in shear['tests'] if r['c']==18];q=np.array([r['velocity'] for r in sub]);v=np.array([r['scalar_speed_squared'] for r in sub])
    ax[1].plot(q,v,'o-',color=ink,ms=3);ax[1].axhline(0,color=grey,lw=.6)
    ax[1].set(xlabel='Signed radius velocity at crossing',ylabel='Volume-preserving scalar speed squared')
    save(f,d,'material')
    j=read('jeans');force=read('force');f,ax=panels();q=[r for r in j['transfer'] if r['g']<=2]
    ax[0].semilogy([r['g'] for r in q],[r['relative_transfer'] for r in q],'o-',color=teal,ms=3)
    ax[0].axhline(1.1,color=rust,ls='--',lw=.8);ax[0].set(xlabel='Fastest Jeans growth rate / H',ylabel='Late transfer of a × potential')
    days=np.geomspace(1/24,365,200);rr=force['absolute_response_bound_over_static_Newtonian']
    ax[1].loglog(days,rr*days**2,color=ink,label='Any pair of allowed paths')
    ax[1].scatter([1],[abs(force['signed_response_over_static_Newtonian'])],s=20,color=rust,label='Prescribed source motion')
    ax[1].set(xlabel='Time since common preparation [days]',ylabel='Differential acceleration / Newtonian');ax[1].legend(frameon=False)
    save(f,d,'force')
if __name__=='__main__':
    main(Path(sys.argv[1]))
