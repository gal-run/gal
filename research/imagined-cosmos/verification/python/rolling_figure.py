"""Measured Pantheon distance shape and evolution of the particle-horizon midpoint."""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'results/rolling-scales.json').read_text())
sn=json.loads((root/'results/rolling-supernova.json').read_text())['compressed']
p=root/'inputs/rolling-pantheon'
z,zh,mb,dm=np.loadtxt(p/'lcparam_DS17f.txt.gz',usecols=(1,2,4,5)).T
S=np.loadtxt(p/'sys_DS17f.txt.gz')[1:].reshape(len(z),len(z))
res=mb-5*np.log10((1+zh)*np.log1p(z));low=(z>=.025)&(z<=.08);high=(z>=.2)&(z<=.6)
err=np.sqrt(np.diag(S)+dm**2);res-=np.mean(res[low])
plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,
    'svg.fonttype':'none','svg.hashsalt':'cosmos-horizon-midpoint','axes.titlelocation':'left'})
fig,(a,b)=plt.subplots(1,2,figsize=(7.25,2.55),layout='constrained',gridspec_kw={'width_ratios':[.94,1.1]})
blue='#225b78';orange='#a04c2c';gray='#70818b'
x=np.array([r['a'] for r in data['epochs']]);y=np.array([r['midpoint_um'] for r in data['epochs']])
a.loglog(x,y,'.-',color=blue,lw=1.4,ms=4,label='Particle-horizon midpoint')
a.axhline(data['density_length_um'],color=orange,lw=1.3,ls='--',label='Constant-density length')
a.axvline(1,color=gray,lw=.65,ls=':');a.text(.96,4.8,'Today',ha='right',fontsize=7,color=gray)
a.set(xlabel='Scale factor (today = 1)',ylabel='Length (µm)',title='Does the crossing persist?',ylim=(2.5,270))
a.legend(frameon=False,fontsize=6.5,loc='upper left');a.grid(axis='y',alpha=.16)
for mask,col,ms in [(~(low|high),gray,2.6),(low,blue,3),(high,orange,3)]:
    b.errorbar(z[mask],res[mask],yerr=err[mask],fmt='o',color=col,ms=ms,lw=.65,alpha=.85,capsize=0)
b.axhline(0,color=blue,lw=.75)
b.plot([.2,.6],[sn['delta_mag']]*2,color=orange,lw=2)
b.set(xscale='log',xlim=(.012,2.6),ylim=(-.21,.40),xlabel='Supernova redshift',ylabel='Residual from coasting (mag)',
      title='What the supernovae measure')
b.set_xticks([.02,.05,.1,.2,.5,1,2],labels=['.02','.05','.1','.2','.5','1','2'])
b.text(.98,.04,'High − low = %.3f ± %.3f mag'%(sn['delta_mag'],sn['full_sigma_mag']),transform=b.transAxes,
       ha='right',va='bottom',fontsize=7);b.grid(axis='y',alpha=.16)
fig.savefig(sys.argv[1],format='svg',metadata={'Date':None})
path=Path(sys.argv[1]);path.write_text('\n'.join(v.rstrip() for v in path.read_text().splitlines())+'\n')
