"""Render four reproducible figures from the measured sky, lapse, current and scattering tests."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
V=Path(__file__).resolve().parents[1]
def read(n):return json.loads((V/'results'/('clock-'+n+'.json')).read_text())
ink,clay,gold,teal='#20394c','#a34632','#866019','#006c72'
models=['regular','bridge','cold'];labels=['Broad','Intermediate','Cold'];colors=[clay,gold,teal]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'legend.fontsize':7,
  'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'svg.hashsalt':'clock-cutoff-2026-v1'})
def panel():return plt.subplots(1,2,figsize=(6.4,2.32),layout='constrained')
def save(fig,d,n):
    p=d/('clock-'+n+'.svg');fig.savefig(p,metadata={'Date':None},bbox_inches='tight',pad_inches=.045);plt.close(fig)
    p.write_text('\n'.join(x.rstrip() for x in p.read_text().splitlines())+'\n')
def main(d):
    d.mkdir(parents=True,exist_ok=True);fits=read('direct');matched=read('matched');f,axes=panel()
    names=['GR','Broad','Middle','Cold'];vals=[matched['reference'],*[fits[m] for m in models]]
    for ax,key,title in zip(axes,['primary','lens_marg'],[r'Primary $\chi^2$ (273 bands)',r'Lensing $\chi^2$ (9 bands)']):
        y=[v[key] for v in vals];ax.bar(range(4),y,color=[ink,*colors],width=.65);ax.set(yscale='log',xticks=range(4),xticklabels=names,ylabel=title,
            ylim=(min(y)*.65,max(y)*1.7))
        for i,x in enumerate(y):ax.text(i,x*1.05,format(x,'.1f'),ha='center',va='bottom',fontsize=6.5)
    save(f,d,'rulers');f,(a,b)=panel();r=read('current')['filters']
    for m,lab,col in zip(models,labels,colors):
        q=r[m+'-smooth'];a.loglog(np.array(q['z'])+1,q['rms'],label=lab,color=col)
        q=matched['models'][m];a.loglog(np.array(q['z'])+1,q['rms'],ls='--',lw=.95,color=col)
    a.axhline(1,ls=':',color=ink);a.set(xlabel='1 + redshift',ylabel='RMS lapse / branch radius');a.legend(frameon=False)
    for typ,style in [('smooth','-'),('adiabatic','--')]:
        q=r['cold-'+typ]['cutoff_rms'];b.plot([float(k) for k in q],list(q.values()),'o'+style,color=teal if typ=='smooth' else ink,markersize=2.5,label=typ.capitalize())
    b.axhline(1,ls=':',color=ink);b.set(xlabel=r'Upper wavenumber [Mpc$^{-1}$]',ylabel='Present RMS / radius');b.legend(frameon=False)
    save(f,d,'radius');f,(a,b)=panel();r0=.002768;chi=np.linspace(.02,2.5,240)
    a.plot(chi,chi**2*(1-r0)/(1-r0*chi**2)-1,color=teal,label='Exact sheet')
    a.plot(chi,2*(chi-1)/(1-r0),'--',color=clay,label='Linear expansion')
    a.axhline(-1,color=ink,ls=':');a.set(xlabel=r'Local clock parameter $t_{\rm loc}/t$',ylabel=r'Lapse perturbation $n/r$');a.legend(frameon=False)
    q=read('current')['turnaround'];ast=q['a_first_expansion_equals_Hstar'];at=q['a_turnaround']
    x=np.linspace(.315,at,400);b.plot(x,np.sqrt(np.maximum(0,1+1/x**3-3/x**2)),color=ink)
    b.axhline(1,ls=':',color=gold);b.scatter([ast,at],[1,0],color=[gold,clay],s=23,zorder=3)
    b.set(xlabel='Patch scale factor',ylabel=r'Material expansion $H_{\rm m}/H_*$')
    save(f,d,'current');f,(a,b)=panel();q=read('scattering')
    for m,lab,col in zip(models,labels,colors):
        t=q['models'][m]['rows'];a.loglog([1+v['z'] for v in t],[v['threshold_over_H'] for v in t],label=lab,color=col)
        b.loglog([1+v['z'] for v in t],[v['windows']['lensing']['sound_energy_over_H'][1] for v in t],color=col)
    a.set(xlabel='1 + redshift',ylabel=r'Scalar threshold $\Lambda_E/H$');a.legend(frameon=False)
    b.axhline(1,ls=':',color=ink);b.set(xlabel='1 + redshift',ylabel=r'Upper lens-window $c_s k/(aH)$')
    save(f,d,'energy')
if __name__=='__main__':main(Path(sys.argv[1]))
