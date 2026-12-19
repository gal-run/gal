"""Figures for source-backed scales, charged covers, high harmonics and cosmological occupation."""
from pathlib import Path
import json,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parents[1]
def data(name):return json.loads((root/'results'/('axion-'+name+'.json')).read_text())
blue='#1c6075'; red='#aa4b31'; grey='#5a626a'; gold='#b57e2b'
plt.rcParams.update({'font.size':8,'axes.titlelocation':'left','svg.fonttype':'none','svg.hashsalt':'axion-replica-paper',
                     'axes.spines.top':False,'axes.spines.right':False})
def canvas():return plt.subplots(1,2,figsize=(7.1,2.45),layout='constrained')
def save(fig,key):
    p=Path(sys.argv[1]).with_name('axion-'+key+'.svg');fig.savefig(p,metadata={'Date':None})
    p.write_text('\n'.join(s.rstrip() for s in p.read_text().splitlines())+'\n');plt.close(fig)
s=data('lengths')
fig,(a,b)=canvas()
labels=['Planck length','Log midpoint','One metre','Particle horizon']
pos=np.log10([s['planck_m'],s['middle_m'],1,s['horizon_m']])
for i,(x,label) in enumerate(zip(pos,labels)):
    a.plot([x,x],[0,i%2+.22],color=grey,lw=.6);a.scatter(x,0,c=blue if i in (0,3) else red,s=20)
    a.text(x,i%2+.28,label,ha='left' if i==0 else 'right' if i==3 else 'center',fontsize=7)
a.axhline(0,c=grey,lw=.65);a.set(xlabel='Log₁₀(length in metres)',xlim=(-38,31),ylim=(-.22,1.85),title='One metre on a logarithmic ruler');a.set_yticks([])
vals=[s['middle_m']*1e6,s['vacuum_length_m']*1e6,52,38.6]
b.barh(range(4),vals,color=[blue,blue,red,gold]);b.set_yticks(range(4),['Log midpoint','Vacuum length','Nearest test','Yukawa limit'])
b.invert_yaxis();b.set(xlabel='Micrometres',title='A real laboratory scale');b.set_xlim(0,100)
for i,v in enumerate(vals):b.text(v+1,i,f'{v:.1f}',va='center',fontsize=7)
save(fig,'scales')
fig,(a,b)=canvas()
q=data('quotient')['examples']; labels=[str(i+1) for i in range(5)];n=np.arange(5)
a.bar(n,[np.log10(float(qi['raw_branch_labels'])) for qi in q],color=blue)
a.scatter(n,np.zeros(5),marker='D',color=red,label='One connected component',s=28,zorder=3)
a.set(title='Five microscopic examples',xlabel='Published example',ylabel='Log₁₀ count',xticks=n,xticklabels=labels,ylim=(-2,32));a.legend(fontsize=6,loc='upper right')
bs=data('basins')['search']; b.scatter(range(len(bs)),[x['start_energy_ratio'] for x in bs],s=18,c=grey,label='Initial')
b.scatter(range(len(bs)),[x['energy_ratio'] for x in bs],s=20,c=red,marker='D',label='After relaxing axions');b.set_yscale('log')
b.set(title='Example 1 at fixed saxions',xlabel='Starting configuration',ylabel='Energy / deposited energy');b.legend(fontsize=6)
save(fig,'cover')
fig,(a,b)=canvas()
q=data('qcd'); points=[v for v in q['sweep'] if 112<=v['N']<=130]
for par,col,mark,lab in ((0,blue,'o','Even number of copies'),(1,red,'s','Odd number of copies')):
    v=[t for t in points if t['N']%2==par];a.plot([x['N'] for x in v],[x['first_harmonic_peak_to_trough_over_observed'] for x in v],marker=mark,ms=3,color=col,label=lab)
a.axhline(1,c=grey,lw=.8);a.set_yscale('log');a.set(xlabel='Number of identical QCD sectors',ylabel='Width / observed density',title='A crossing in the chiral benchmark');a.legend(fontsize=6)
z=q['shape_sensitivity'];b.plot([v['z'] for v in z],[v['fixed_even_width_ratio'] for v in z],'-o',c=blue,ms=4)
b.axhline(1,c=grey,lw=.8);b.set_yscale('log');b.set(xlabel='Up-to-down quark mass ratio',ylabel='Width / observed density',title='Hold 120 sectors fixed')
save(fig,'harmonics')
fig,(a,b)=canvas()
h=data('history');r=h['even_linear_history']
for model,label,c in [('published_chiral_benchmark','Chiral benchmark',blue),('width_conditioned_to_observed','Width set to observed',red)]:
    z=[t for t in r if t['normalization']==model]
    a.plot([t['f_over_M'] for t in z],[-t['log10_allowed_initial_angle'] for t in z],'-o',c=c,ms=4,label=label)
a.set_xscale('log');a.set_yscale('log');a.set(xlabel='Axion period scale / reduced Planck mass',ylabel='−log₁₀ allowed initial angle',title='Keeping the hilltop today');a.legend(fontsize=6)
for j,(name,value) in enumerate([('Published curvature',h['odd_relative_excess_at_patch_edge']),('Hubble-slow bound',h['slow_patch_relative_excess_upper'])]):
    b.barh(j,-np.log10(value),color=(red,blue)[j]);b.text(1,j,name,ha='left',va='center',fontsize=7,color='white')
b.set_yticks([]);b.set(xlabel='Orders below observed density',title='Odd case within the EDM patch',xlim=(0,21))
save(fig,'history')
