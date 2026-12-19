"""Make the manuscript figures from the calculated bounds and the finite-volume quantum studies."""
from pathlib import Path
import json
import math
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
def read(n):return json.loads((ROOT/'results'/('bounce-thermal-'+n+'.json')).read_text())
navy='#19566b'; red='#a84332'; gold='#a47723'; grey='#526068'
plt.rcParams.update({'font.size':8,'axes.titlelocation':'left','svg.fonttype':'none','svg.hashsalt':'bounce-thermal-202611',
    'axes.spines.top':False,'axes.spines.right':False})
def canvas():return plt.subplots(1,2,figsize=(7.1,2.65),layout='constrained')
def save(fig,key):
    p=Path(sys.argv[1]).with_name('hot-bounce-'+key+'.svg')
    fig.savefig(p,metadata={'Date':None});p.write_text('\n'.join(x.rstrip() for x in p.read_text().splitlines())+'\n')
    plt.close(fig)

f=read('focusing');fig,(a,b)=canvas()
D=np.geomspace(3,250,110);product=f['masers']['NGC4258']['photon_T_max_eV']*f['masers']['NGC4258']['D_lower_Mpc']
a.plot(D,product/D,c=navy)
for host,label,offset in [('NGC4258','NGC 4258',(4,5)),('NGC5765b','NGC 5765b',(-63,8)),('NGC6264','NGC 6264',(0,-14))]:
    v=f['masers'][host];xy=(v['D_lower_Mpc'],v['photon_T_max_eV'])
    a.scatter(*xy,c=red,s=17);a.annotate(label,xy,xytext=offset,textcoords='offset points',fontsize=7)
a.set(xscale='log',yscale='log',title='A maser sets a thermal ceiling',xlabel='Geometric distance (Mpc)',ylabel='Maximum photon temperature (eV)')
T=np.geomspace(1e0,1e5,100)
for host,col,lab in [('NGC4258',navy,'NGC 4258'),('NGC5765b',red,'NGC 5765b')]:
    cap=f['masers'][host]['photon_T_max_eV'];b.plot(T,np.maximum(1,(T/cap)**3),c=col,label=lab)
b.set(xscale='log',yscale='log',title='Photon production after a hot bounce',xlabel='Actual bounce temperature (eV)',ylabel='Minimum later entropy / bounce entropy');b.legend(fontsize=7)
save(fig,'optics')

s=read('critical');fig,(a,b)=canvas()
R=np.linspace(.54,1.2,240)
for A,col,ls,label in [(0.94,navy,'-','Two turns'),(1.,grey,'--','Critical'),(1.06,red,'-','No turn')]:
    a.plot(R,A*R**2-1+.25/R**2,c=col,ls=ls,label=label)
a.axhline(0,c='black',lw=.55);a.set(title='A vacuum shift removes the static seed',xlabel='Curvature radius (model units)',ylabel='Squared expansion speed',ylim=(-.085,.4));a.legend(fontsize=6)
z=np.linspace(0,16,200);obs=s['observed_omega_vac_for_comparison'];g=f['omega_gamma'];baryon=.02233
for v,c,l in [(g*(1+z)**4,navy,'Photons'),(g*(1+z)**4+.5*baryon*(1+z)**3,red,'Photons and baryons')]:
    b.plot(z,v/obs,c=c,label=l)
b.axhline(1,c=grey,ls='--',lw=.8);b.axvline(s['galaxy_z_lower'],c=gold,ls=':',lw=1)
b.set(title='Vacuum required to turn around',xlabel='Minimum redshift of the bounce',ylabel='Required / observed vacuum density',yscale='log');b.legend(fontsize=6)
save(fig,'critical')

s=read('scale');fig,(a,b)=canvas()
S=np.geomspace(1e7,1e96,180);x0=s['observed_comparison']['S_photon_full'];y0=s['observed_comparison']['rho_over_M4']
a.plot(np.log10(S),np.log10(y0)-(4/3)*np.log10(S/x0),c=navy);a.scatter(np.log10(x0),np.log10(y0),s=24,c=red)
a.set(title='Choosing entropy chooses the scale',xlabel='Log₁₀ total photon entropy',ylabel='Log₁₀ vacuum density / Planck density')
factors=[s['continuum'][0]['rho_over_M4'],s['continuum'][-1]['rho_over_M4'],y0]
for j,(val,col,label) in enumerate(zip(factors,[navy,gold,red],['Photons','106.75 degrees','Observed reference'])):
    b.plot([-123,np.log10(val)],[j,j],c=col,lw=2);b.scatter(np.log10(val),j,c=col,s=17)
b.set_yticks(range(3),['Photons','106.75 degrees','Observed reference']);b.invert_yaxis()
b.set(title='Continuum entropy saturation',xlabel='Log₁₀ vacuum density / Planck density',xlim=(-124,8));save(fig,'scale')

s=read('maxwell');fig,(a,b)=canvas();q=s['curve']
for key,col,style,title in [('physical_half',navy,'-','Conventional Casimir energy'),('normal_half',red,'--','Subtracted zero-point term')]:
    a.plot([v['beta'] for v in q],[v[key] for v in q],c=col,ls=style,label=title)
for i,label,col in [('scalar','Real scalar',gold),('weyl','Weyl fermion',grey)]:
    m=next(q['maximum'] for q in read('species')['species'] if q['species']==i)
    xy=(m['beta'],m['sharp_hemisphere_max']);a.scatter(*xy,s=18,marker='D',color=col)
    a.annotate(label,xy,xytext=(5,4),textcoords='offset points',fontsize=6)
a.axhline(1,c=grey,lw=.8);a.scatter(s['dimensionless_beta_peak'],s['sharp_half_max'],c=navy,s=16)
a.set(title='The discrete photon spectrum',xlabel='Inverse temperature / radius',ylabel='Half the Gibbs entropy / area entropy',ylim=(0,1.32),xlim=(0,7));a.legend(fontsize=6)
x=np.linspace(.25,5,160);b.plot(x,np.pi*x**3/(4*(x*x+.5)**2),c=navy,label='Includes vacuum energy')
b.plot(x,np.pi*x/(4*(1+x*x)),c=red,ls='--',label='Vacuum subtracted')
b.axvspan(1,5,color=navy,alpha=.055);b.scatter(np.sqrt(1.5),3*np.pi*np.sqrt(6)/64,c=navy,s=16)
b.set(title='A strongly coupled thermal comparator',xlabel='Black-hole radius / AdS length',ylabel='Half the thermal entropy / area entropy',ylim=(0,.5),xlim=(.2,5));b.legend(fontsize=6)
save(fig,'quantum')

s=read('regional');fig,(a,b)=canvas();grid=s['grids'][-1]
rows=sorted([r for r in grid['rows'] if abs(r['theta']-math.pi/2)<1e-6],key=lambda r:r['beta'])
bs=np.array([r['beta'] for r in rows])
a.plot(bs,[r['entropy_change']/r['bulk'] for r in rows],'-o',c=red,ms=3,label='Stress term only')
a.plot(bs,[r['relative_to_first_law'] for r in rows],'-o',c=navy,ms=3,label='Includes scalar surface term')
a.axhline(1,c=grey,lw=.8);a.set(title='A boundary term changes the test',xlabel='Inverse temperature / radius',ylabel='Measured ΔS / modular upper bound');a.legend(fontsize=6)
for grid,c in zip(s['grids'],(gold,red,navy)):
    vals=sorted([q for q in grid['rows'] if q['beta']==4],key=lambda v:v['theta'])
    b.plot([r['theta']/np.pi for r in vals],[r['ratio_to_horizon'] for r in vals],'-o',ms=3,c=c,label=str(grid['radial_sites'])+' radial sites')
b.axhline(.75,c=grey,ls='--',lw=.7);b.set(title='Entropy of a spatial region',xlabel='Angular radius / π',ylabel='Vacuum-subtracted ΔS / area entropy',ylim=(0,1.05));b.legend(fontsize=6)
save(fig,'regional')
