"""Render the four manuscript figures from the measured and replayed products."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
V=Path(__file__).resolve().parents[1]
def read(n):return json.loads((V/'results'/('cone-'+n+'.json')).read_text())
ink,teal,clay,gold='#20394c','#006c72','#a34632','#866019'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'legend.fontsize':6.7,'axes.spines.top':False,
 'axes.spines.right':False,'axes.linewidth':.65,'svg.hashsalt':'transfer-cone-2026-v1'})
def panel():return plt.subplots(1,2,figsize=(6.38,2.32),layout='constrained')
def save(f,d,n):
    p=d/('cone-'+n+'.svg');f.savefig(p,metadata={'Date':None},bbox_inches='tight',pad_inches=.045);plt.close(f)
    p.write_text('\n'.join(i.rstrip() for i in p.read_text().splitlines())+'\n')
def main(d):
    d.mkdir(exist_ok=True,parents=True);q=read('identify');models=['regular','bridge','cold'];labels=['Broad','Intermediate','Cold']
    f,(a,b)=panel();k=q['k_Mpc_inverse']
    for m,lab,col in zip(models,labels,[clay,gold,teal]):
        rows=q['models'][m]['ideal']['1.5'];a.loglog(k,[max(1e-12,r['normalized_rival_null']) for r in rows],'o-',ms=3,lw=1.3,color=col,label=lab)
    a.set(xlabel=r'Wavenumber $k$ [Mpc$^{-1}$]',ylabel='Fraction outside response plane');a.legend(frameon=False)
    ms=[6,15,35,72]
    for i,col in enumerate([teal,gold,clay]):
        b.plot(ms,[q['models']['regular']['angular'][str(l)]['integrated_corr_eigenvalues'][i] for l in ms],'o-',lw=1.2,ms=3,color=col,label=['Smallest','Middle','Largest'][i])
    b.axhline(0,lw=.6,color=ink);b.set(xlabel='Angular multipole',ylabel='Windowed correlation eigenvalue',ylim=(-.08,2));b.legend(frameon=False)
    save(f,d,'rank')
    f,(a,b)=panel();s=read('survey');mesh=read('mesh')
    for m,lab,col in zip(models,labels,[clay,gold,teal]):
        n=[1,4,12,32,80];v=[s[m][f'gr-{n0}-free']['conditional'][-1]['upper'] for n0 in n]
        a.loglog(n,v,'o-',ms=3,lw=1.2,color=col,label=lab)
    a.set(xlabel='Number of free spectral knots',ylabel='Template distance');a.legend(frameon=False)
    for i,(m,col) in enumerate(zip(models,[clay,gold,teal])):
        lo=mesh[m]['lower'];hi=mesh[m]['upper']
        b.plot([i,i],[lo,hi],color=col,lw=4);b.scatter([i,i],[lo,hi],facecolors='white',edgecolors=col,s=22)
    b.set(xlim=(-.5,2.5),xticks=range(3),xticklabels=['Broad','Intermed.','Cold'],ylabel='Full-grid lower and upper bounds',ylim=(-.2,4.2));save(f,d,'windows')
    f,(a,b)=panel();r=read('sky-control');direct=read('direct')
    labs=['Reference','Broad','Intermed.','Cold'];ys=[r['reference']['native']]+[direct[m+'-12-free-smooth']['native'] for m in models]
    for z,ky,yl in [(a,'primary',r'Primary $\chi^2$ (273 bands)'),(b,'lens_marg',r'Lensing $\chi^2$ (9 bands)')]:
        z.bar(range(4),[y[ky] for y in ys],color=[ink,clay,gold,teal],width=.62)
        z.set(yscale='log',xticks=range(4),xticklabels=labs,ylabel=yl);z.tick_params(axis='x',labelsize=7)
    save(f,d,'polarization')
    f,(a,b)=panel();s=read('scale');cases=s['cases']
    a.barh(range(3),[np.log10(cases[k]['H_over_target']) for k in ['one_scalar','photon','free_SM_UV']],color=[gold,teal,clay],height=.54)
    a.set(yticks=range(3),yticklabels=['Real scalar','Photon','Free SM'],xlabel=r'$\log_{10}(H_+/H_{\rm late})$',xlim=(0,65))
    b.scatter([0,1],[np.log10(1991/720),np.log10(s['required_a'])],s=37,color=[clay,ink],zorder=3)
    b.plot([0,1],[np.log10(1991/720),np.log10(s['required_a'])],ls=':',color='.55',lw=1)
    b.set(xticks=[0,1],xticklabels=['Free SM','Required'],xlim=(-.3,1.3),ylabel=r'$\log_{10}$ Euler coefficient',ylim=(-6,134))
    save(f,d,'scale')
if __name__=='__main__':main(Path(sys.argv[1]))
