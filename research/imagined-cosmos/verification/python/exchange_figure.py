"""Horizon clock response and constant-field branches from the verified study."""
from pathlib import Path
import json
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def read(n):return json.loads((ROOT/'results'/('hole-'+n+'.json')).read_text())
plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,
 'svg.fonttype':'none','svg.hashsalt':'imagined-cosmos-horizon-exchange','axes.titlelocation':'left'})
fig,(left,right)=plt.subplots(1,2,figsize=(7.4,2.55),layout='constrained')
teal='#17695e';red='#ad503b';gray='#536577'
x=np.linspace(0,1,301);d=1+x+x*x;v=3*(x*(1+x)/2)**(2/3)
z=(1+x*x)*(1+2*x)*(2+x)
proper=np.sqrt(4*d*d*(d*d+d*v+v*v)/(3*z*z))
coord=(1-x)*np.sqrt(3*d)/(3*(1+x*x))
left.plot(x,proper,color=teal,lw=1.9,label='Freely falling clock')
left.plot(x,coord,'--',color=gray,lw=1.3,label='Static coordinate time')
left.scatter([0,1],[proper[0],proper[-1]],s=15,color=teal,zorder=5)
left.set(xlabel='Black-hole / cosmological horizon radius',ylabel='Normalized field drift',ylim=(-.04,1.12),
         title='A clock between two horizons')
left.grid(axis='y',alpha=.16);left.legend(frameon=False,fontsize=6,loc='lower left')
q=read('bifurcation');bench=q['stationary_examples']
threshold=np.sqrt(3*bench['mass_squared']/(8*bench['eta']));fold=(9/64)**(1/3)
def offset(L):return L-16*L**4/9+.1**2/4
for a,b,col,label in [(threshold,fold,teal,'Stable'),(fold,.843,red,'Growing perturbation')]:
    L=np.linspace(a,b,200);right.plot(offset(L),L,color=col,lw=1.9,label=label)
for row in q['branches']:
    right.plot(row['vacuum_offset'],row['Lambda'],'o',color=teal if row['stable_homogeneous'] else red,ms=4)
right.axvline(0,color=gray,lw=.55)
right.set(xlabel='Additive vacuum density (model units)',ylabel='de Sitter curvature (model units)',
          title='Two branches at the same vacuum density',ylim=(.15,.88))
right.grid(axis='y',alpha=.16);right.legend(frameon=False,fontsize=6,loc='lower left')
fig.savefig(sys.argv[1],format='svg',metadata={'Date':None})
path=Path(sys.argv[1]);path.write_text('\n'.join(k.rstrip() for k in path.read_text().splitlines())+'\n')
