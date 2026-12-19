"""Plot measured and predicted supernovae, and the event-horizon vacuum bound."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

folder=Path(__file__).resolve().parents[1]/'results'
data=json.loads((folder/'inventory-prediction.json').read_text())
C=np.sqrt(8*np.pi/3);blue='#1c5672';copper='#a44730';gray='#45545a'
plt.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,
    'svg.fonttype':'none','svg.hashsalt':'cosmos-inventory','axes.titlelocation':'left'})
fig,(a,b)=plt.subplots(1,2,figsize=(7.25,2.48),layout='constrained',gridspec_kw={'width_ratios':[1.16,1]})
axes=[('Observed',data['observation'],data['observation']+np.array([-1,1])*1.96*data['observation_sigma'],gray),
      ('Constant vacuum',None,None,blue),('Exact horizon',None,None,copper)]
for i,(label,mid,xrng,color) in enumerate(axes):
    if i:
        item=data['models'][['LCDM','event'][i-1]]['raw'];xrng=item['predicted_contrast_interval'][::2];mid=item['predicted_contrast_interval'][1]
    a.plot(xrng,[2-i,2-i],lw=2.4,color=color,solid_capstyle='round')
    a.plot(mid,2-i,'o',ms=4.5,color=color)
a.set_yticks([2,1,0],labels=[x[0] for x in axes]);a.set_ylim(-.55,2.58)
a.set_xlim(-.03,.214);a.set_xlabel('High-minus-low brightness residual (mag)')
a.set_title('An independent matter inventory');a.grid(axis='x',alpha=.17)
coeff=np.linspace(0,.973,180)
b.plot(coeff,1/(1-coeff**2),color=blue,lw=1.8)
b.axvspan(1,3.12,color='#ecd7cc',alpha=.8);b.axvline(1,color=gray,lw=.8)
b.axvline(C,color=copper,ls='--',lw=1)
b.text(1.15,2.48,'No future-complete\nsolution with a positive\nvacuum floor',fontsize=7,color='#573f34')
b.text(C-.05,10.5,'Exact coefficient',ha='right',fontsize=6.6,color=copper)
b.set(xlim=(0,3.12),yscale='log',ylim=(.85,23),xlabel='Horizon coefficient C',
      ylabel='Minimum expansion rate squared / v',title='What a positive vacuum permits')
b.set_yticks([1,2,5,10,20],labels=['1','2','5','10','20']);b.grid(axis='y',alpha=.17)
fig.savefig(sys.argv[1],format='svg',metadata={'Date':None})
p=Path(sys.argv[1]);p.write_text('\n'.join(x.rstrip() for x in p.read_text().splitlines())+'\n')

def save_chart(fig,name):
    dest=Path(sys.argv[1]).with_name(name+'.svg')
    fig.savefig(dest,format='svg',metadata={'Date':None})
    dest.write_text('\n'.join(line.rstrip() for line in dest.read_text().splitlines())+'\n')
    plt.close(fig)

from horizon_inventory import Survey,COEFF
fit=json.loads((folder/'inventory-fit.json').read_text())
from contextlib import chdir
with chdir(folder.parent):
    sn=Survey()
fig,(a,b)=plt.subplots(1,2,figsize=(7.25,2.25),layout='constrained')
input_rows=json.loads((folder.parent/'inputs/inventory-measurements.json').read_text())['masers']
v=np.array([g['velocity_CMB_kms'] for g in input_rows]);D=np.array([g['D_Mpc'] for g in input_rows])
er=np.array([[g[k] for g in input_rows] for k in ('minus_Mpc','plus_Mpc')])
a.errorbar(v/1000,D,yerr=er,xerr=np.repeat(.25,len(D)),fmt='o',ms=3.5,color=blue,lw=.9)
a.plot([0,10.5],[0,10500/73.9],color=gray,ls=':',lw=.9)
a.set(xlabel='CMB-frame velocity (1000 km/s)',ylabel='Angular distance (Mpc)',title='Six geometric distance anchors')
grid=np.linspace(.003,.41,101)
for model,c,col,label in [('event',COEFF,copper,'Fixed horizon'),('LCDM',0,blue,'Constant vacuum')]:
    chi=np.array([sn.stats(t,c)[0] for t in grid])
    b.plot(grid,chi,color=col,lw=1.6,label=label)
    xx=fit['fits'][model]['SN_only'];b.plot(xx['Omega_m'],xx['chi2'],'o',ms=3.5,color=col)
b.axvspan(.2088,.3638,color=gray,alpha=.10)
b.set(xlim=(0,.41),ylim=(32,144),xlabel='Total matter fraction today',ylabel='Supernova χ²',title='The distance fit moves with matter')
b.legend(frameon=False,fontsize=6.5,loc='upper left');save_chart(fig,'horizon-anchors')

from horizon_vacuum_shift import local_solution
from scipy.integrate import solve_ivp
fig,(a,b)=plt.subplots(1,2,figsize=(7.25,2.15),layout='constrained')
n=np.linspace(0,6,151)
for cc,col,label in [(1.,gray,'C = 1'),(COEFF,copper,'C = 2.894')]:
    def rhs(x,y):return [-1/np.sqrt(cc**2+(np.exp(2*x)+.2*np.exp(-x))*np.exp(2*y[0]))]
    u=solve_ivp(rhs,(0,6),[0.],rtol=1e-11,atol=1e-12,t_eval=n)
    curve=np.exp(u.y[0]);x=local_solution(cc,1.,1.,.2);left=x['D_over_a_at_cut']
    a.plot(n,curve,label=label,color=col,lw=1.7)
    a.axhline(left,ls=':',lw=.9,color=col)
    b.plot(n,curve-left,label=label,color=col,lw=1.7)
a.set(title='Integrating the local equation',xlabel='Expansion after today, ln a',ylabel='Local candidate D/a')
a.legend(frameon=False,fontsize=6.5)
b.set(title='Integrating the actual light path',xlabel='Expansion after today, ln a',ylabel='Remaining comoving light distance')
b.axhline(0,lw=.7,color=gray);save_chart(fig,'horizon-boundary')

fig,(a,b)=plt.subplots(1,2,figsize=(7.25,2.2),layout='constrained')
p=json.loads((folder/'inventory-primordial.json').read_text());x=np.array([r['k_Dpost'] for r in p['spectrum']])
y=np.array([r['h_power'] for r in p['spectrum']])
a.loglog(x,y,'.-',color=blue,ms=3.6,lw=1.5)
a.plot(p['twice_plateau_k_Dpost'],2.,'o',ms=4,color=copper)
a.axhline(1,lw=.8,ls=':',color=gray)
a.set(title='An inflationary tensor forecast',xlabel='Wavenumber × conformal distance',ylabel='Power / short-wave plateau')
s=json.loads((folder/'inventory-tensor-sky.json').read_text())
for xx,vv,lbl,col in [(s['CLASS_matched_today']['k_Mpc'],s['CLASS_matched_today']['Theta_2'],'CLASS hierarchy',blue),
          (s['boltzmann']['native_k_Mpc'],s['boltzmann']['native_transfer'],'CAMB table',copper)]:
    xx=np.array(xx);ratio=np.abs(vv)/xx**2
    b.semilogx(xx,ratio/ratio[-1],'.-',ms=3.6,lw=1.3,label=lbl,color=col)
b.set(title='Large-angle transfer check',xlabel='Wavenumber (Mpc⁻¹)',ylabel='|Quadrupole| / k², normalized')
b.legend(frameon=False,fontsize=6.5);b.grid(axis='y',alpha=.15);save_chart(fig,'horizon-tensors')
