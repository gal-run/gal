"""Manuscript figures generated from native histories, sky measurements and clock identities."""
from pathlib import Path
import json,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
V=Path(__file__).resolve().parents[1]
def read(path):return json.loads((V/path).read_text())
ink,teal,clay,gold='#20394c','#006c72','#a34632','#866019'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'legend.fontsize':6.5,'axes.spines.top':False,
    'axes.spines.right':False,'axes.linewidth':.65,'svg.hashsalt':'primordial-currents-v1'})
def panels():
    f,axes=plt.subplots(1,2,figsize=(6.38,2.32),layout='constrained')
    return f,axes
def save(f,d,n):
    path=d/('primordial-'+n+'.svg')
    f.savefig(path,metadata={'Date':None},bbox_inches='tight',pad_inches=.04);plt.close(f)
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
def main(out):
    out.mkdir(exist_ok=True,parents=True)
    q=read('results/primordial-current.json');x=np.array(q['sample_scale_factors']);f,(a,b)=panels()
    for name,c,label in [('regular',ink,'Adiabatic'),('correlated',teal,r'Charge entropy $+0.5$')]:
        r=q['matched'][name+'@0.007']['0.025']['p']
        a.loglog(x,np.abs(r['ode']),color=c,label=label)
        a.scatter(x,np.abs(r['native']),s=16,facecolors='white',edgecolors=c,linewidths=.8,zorder=3)
    a.set(xlabel='Scale factor',ylabel=r'Scalar clock $|H\,\delta\phi/\dot\phi|$');a.legend(frameon=False)
    for mode,c,label in [('regular',ink,'Adiabatic'),('correlated',teal,'Positive entropy'),('anticorrelated',clay,'Negative entropy')]:
        r=q['matched'][mode+'@0.007']['0.025']['S'];b.semilogx(x,r['ode'],color=c,label=label)
        b.scatter(x,r['native'],s=15,facecolors='white',edgecolors=c,zorder=3)
    b.set(xlabel='Scale factor',ylabel='Charge contrast minus matter contrast',ylim=(-.67,.68));save(f,out,'states')
    data=read('inputs/primordial-isw-bands.json')['bins'];r=read('results/primordial-controls.json');s=r['physical_scores']
    f,axs=panels()
    for ax,cat,title in zip(axs,['qso1','qso2'],[r'$1<z<2$',r'$2<z<3$']):
        obs=data[cat]['groups']['cross'];ell=np.array(obs['ell']);sig=np.sqrt(np.diag(obs['covariance']))
        ax.axhline(0,color='.73',lw=.6)
        ax.errorbar(ell,np.array(obs['data'])/sig,yerr=np.ones(len(ell)),fmt='o',ms=3.8,color=ink,linewidth=.8,label='Measured')
        for m,c,st,label in [('gr',teal,'-','Standard gravity'),('regular-early',clay,'--','Rolling field')]:
            ar=s[m]['all']['bins'][cat];ax.plot(ell,ar['auto_bias']*np.array(ar['cross_model'])/sig,st,color=c,lw=1.5,label=label)
        ax.set(xscale='log',xlabel='Multipole',title=title,xticks=ell,xticklabels=[str(round(i)) for i in ell])
    axs[0].set_ylabel(r'Temperature–counts $C_\ell/\sigma_{\rm band}$');axs[0].legend(frameon=False)
    save(f,out,'quasars')
    f,(a,b)=panels();cols=[teal,clay,gold,ink];m=['gr','regular-early','bridge-early','cold-early']
    a.bar(range(4),[s[z]['linear']['cross_at_auto_bias'] for z in m],color=cols,width=.62)
    a.set(xticks=range(4),xticklabels=['GR','0.1','0.002','2e−8'],xlabel='Gravity model or width parameter ε',ylabel=r'Cross-correlation residual $\chi^2$')
    vals=np.array(r['entropy_scans']['linear']);b.plot(vals[:,0],vals[:,1],color=clay,label='Rolling field')
    b.axhline(s['gr']['linear']['cross_at_auto_bias'],color=teal,ls='--',label='Standard gravity')
    b.set(xlabel='Correlated charge per unit curvature',ylabel=r'Cross-correlation residual $\chi^2$',ylim=(41,65))
    b.legend(frameon=False);save(f,out,'precision')
    f,(a,b)=panels();m=read('results/primordial-micro.json');j0=m['parameters']['j0'];W=m['parameters']['W']
    sc=np.geomspace(.12,7,420);j=j0/sc**3
    a.axhline(0,color='.7',lw=.7);a.semilogx(sc,j/(j+W),color=teal,label=r'$H^2/H_*^2$')
    a.semilogx(sc,j*(j-W/2)/(j+W)**2,color=clay,label=r'$(\ddot a/a)/H_*^2$')
    a.axvline(m['crossing_scale_factor'],color='.45',lw=.8,ls=':')
    a.set(xlabel='Scale factor',ylabel='Response to a constant vacuum shift');a.legend(frameon=False)
    u=np.linspace(0,6,320);b.plot(u,2*((1+1.5*u)**(1/3)-1),color=teal,label='Matter dominated')
    b.plot(u,1-np.exp(-u),color=clay,label='Constant Hubble rate')
    b.axhline(1.5,color=ink,ls=':',lw=.9,label='Galaxy at emission')
    b.set(xlabel=r'Elapsed time $H_0(t-t_0)$',ylabel=r'Comoving light travel $H_0\chi/c$',ylim=(0,2.5));b.legend(frameon=False)
    save(f,out,'tides')
if __name__=='__main__':main(Path(sys.argv[1]))
