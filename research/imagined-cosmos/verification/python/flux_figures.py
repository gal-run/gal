"""Figures contrasting the cardinality of vacuum-energy support with dynamical occupation."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
root=Path(__file__).resolve().parents[1]
def get(n):return json.loads((root/'results'/('flux-'+n+'.json')).read_text())
def canvas():return plt.subplots(1,2,figsize=(7.15,2.52),layout='constrained')
def save(fig,key):
    path=Path(sys.argv[1]).with_name('flux-'+key+'.svg');fig.savefig(path,metadata={'Date':None})
    path.write_text('\n'.join(s.rstrip() for s in path.read_text().splitlines())+'\n');plt.close(fig)
blue='#245f7b';red='#a94e32';gray='#52606c';pale='#b5c2cb'
plt.rcParams.update({'font.size':8,'axes.titlelocation':'left','svg.fonttype':'none','svg.hashsalt':'flux-spectrum',
                     'axes.spines.top':False,'axes.spines.right':False})
fig,(a,b)=canvas()
n,m=np.meshgrid(np.arange(5),np.arange(5));D=m-n
cm=plt.get_cmap('cividis',9);norm=BoundaryNorm(np.arange(-4.5,5.5,1),9)
a.scatter(n,m,c=D,cmap=cm,norm=norm,s=92,edgecolors='white',linewidths=.5)
a.plot([0,4],[0,4],lw=.6,c=gray,ls='--');a.set(xlabel='First flux integer',ylabel='Second flux integer',
    title='25 labels on nine diagonals',xlim=(-.5,4.5),ylim=(-.5,4.5));a.set_xticks(range(5));a.set_yticks(range(5))
modes=np.arange(-4,5);b.bar(modes,5-abs(modes),color=cm(norm(modes)),width=.75)
b.set(xlabel='Difference of flux integers',ylabel='Number of labels',title='Multiplicity at each difference');b.set_xticks([-4,-2,0,2,4]);b.set_yticks([1,2,3,4,5])
save(fig,'labels')
fig,(a,b)=canvas();bench=get('spectrum')['benchmarks']
for ax,q,W,display in [(a,bench[0],-8,'30 pairs'),(b,bench[1],-32,'12 pairs')]:
    need=120+W;have=q['log10_capacity']
    ax.barh([1,0],[have,need],color=[blue,pale],height=.46)
    ax.text(have+2,1,f'{have:.1f}',va='center',fontsize=7);ax.text(need+2,0,str(need),va='center',fontsize=7)
    ax.set_yticks([1,0],labels=['Available ceiling','Required minimum']);ax.set(xlim=(0,127),ylim=(-.56,1.55),xlabel='Number of distinct energies, log₁₀',title=rf'{display}, $W=10^{{{W}}} M^4$')
    ax.grid(axis='x',alpha=.14)
save(fig,'capacity')
fig,(a,b)=canvas();ew=get('electroweak')
v=ew['v_GeV'];x=np.linspace(0,1.47,250);a.plot(x,x**4-2*x*x,color=blue)
a.axhline(0,color=pale,lw=1);a.plot([0,1],[0,-1],'o',color=red,ms=4)
a.set(xlabel='Higgs field / weak scale',ylabel='Potential / symmetry-breaking depth',title='A width from particle measurements')
x=np.arange(2);f=[ew['comparisons'][1]['full_depth_max_covered_fraction'],ew['comparisons'][1]['experimental_mass_band_max_covered_fraction']]
b.barh(x,np.log10(f),left=0,color=[red,blue],height=.48);b.set_yticks(x,labels=['Full depth','Mass-error band'])
for j,vf in enumerate(f):b.text(np.log10(vf)-.04,j,f'{100*vf:.3g}%',ha='right',va='center',fontsize=7)
b.set(xlim=(-4.2,.02),xlabel='Maximum covered fraction, log₁₀',title='12-pair model at measured tolerance',ylim=(-.6,1.6))
b.grid(axis='x',alpha=.14);save(fig,'particles')
fig,(a,b)=canvas();dy=get('dynamics');time=dy['network']['finite_time'];t=[p['time_in_fastest_rate_units'] for p in time]
a.plot(t,[p['ever_hit_target'] for p in time],'o-',c=blue,label='Ever reached')
a.plot(t,[p['at_target'] for p in time],'s--',c=red,label='Occupied')
a.set(xscale='log',xlabel='Time in fastest-transition units',ylabel='Probability',ylim=(-.04,1.04),title='One target in a 25-state network');a.legend(frameon=False,fontsize=7,loc='upper left')
k=np.arange(1,13);split=.02*np.cos(k*np.pi/13);b.plot(np.zeros(len(k)),k,'o',ms=3,c=gray,label='Uncoupled copies');b.plot(split,k,'x',c=red,label='Coherent hopping')
b.set(xlabel='Eigenvalue shift (model units)',ylabel='Mode index',title='Only a physical splitting adds levels')
b.set_xticks([-.02,0,.02]);b.legend(frameon=False,fontsize=6.6,loc='lower left')
save(fig,'pathways')
