"""Publication figures for fixed flux sectors and an observed directional distance contrast."""
from pathlib import Path
import json,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parents[1]
dest=Path(sys.argv[1]).parent
def result(k): return json.loads((root/'results'/('fourform-'+k+'.json')).read_text())
def panels():
    return plt.subplots(1,2,figsize=(7.15,2.47),layout='constrained')
def save(fig,name):
    path=dest/('fourform-'+name+'.svg')
    fig.savefig(path,metadata={'Date':None})
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
    plt.close(fig)
blue='#235f81';red='#a34a2e';dark='#313c46';light='#adb9c2'
plt.rcParams.update({'font.size':8,'axes.titlelocation':'left','axes.spines.top':False,'axes.spines.right':False,
    'axes.labelcolor':dark,'axes.titlecolor':dark,'svg.fonttype':'none','svg.hashsalt':'fourform-observations'})

fig,(a,b)=panels()
from operator import itemgetter
p=sorted([e for e in result('boundary')['relaxed_gravitational_coupling'] if e['reference_X']=='1e-120'],key=itemgetter('vacuum_shift'))
p.sort(key=lambda e:float(e['vacuum_shift']))
for key,label,clr,marker in [('tidal_ratio','Relative tide',blue,'o'),('G_over_G0','Newton constant',red,'s')]:
    a.plot([float(e['vacuum_shift']) for e in p],[e[key] for e in p],label=label,color=clr,lw=1.4,marker=marker,ms=4)
a.axhline(1,color=light,lw=1,ls='--');a.set(xlabel='Added vacuum density (model units)',ylabel='Value / reference',title='The cost of changing gravity')
a.legend(frameon=False,fontsize=7,loc='upper left')
p=result('transition')['cases']
t=[e['transition_time'] for e in p];y=[e['original']['average_curvature'] for e in p]
b.plot(t,y,'o-',c=blue,label='Conserved transition')
b.plot(t,[e['shifted']['average_curvature'] for e in p],'o',mfc='none',mec=red,ms=8,label='After a constant shift')
b.set(xlabel='Transition time (model units)',ylabel='Volume-averaged scalar curvature',title='A clock inside a finite history')
b.legend(frameon=False,fontsize=7);save(fig,'flux')

fig,(a,b)=panels()
p=result('topology');ms=np.array([10.**j for j in range(0,126,5)])
a.plot(np.log10(ms),np.log10(8*np.pi/ms),'.',color=blue,label='Sampled integer sectors')
a.axhline(np.log10(p['target_X_over_M2']),color=red,ls='--',label='Observed benchmark',lw=1.2)
a.set(xlabel='Gravitational winding, log₁₀ m',ylabel='Curvature in Planck units, log₁₀',title='An allowed family spans the scale')
a.legend(frameon=False,fontsize=6.6)
seq=p['KE_euler_closure'];b.plot([s['degree'] for s in seq],[s['X_over_M2_euler_flux_unit_ratio'] for s in seq],'o-',color=blue,ms=4)
b.axhline(2*np.pi/33,color=red,lw=1,ls='--')
b.set(xlabel='Del Pezzo degree d',ylabel='Curvature / reduced Planck mass²',title='An Euler-number prescription');b.set_xticks([1,3,5,7,9])
save(fig,'lattice')

fig,(a,b)=panels();q=result('quantum')
t=np.linspace(0,1,501)
for ns,weights,color,label in [([1,4],[.5,.5],blue,'Two windings'),([1,4,9],[.2,.5,.3],red,'Three windings')]:
    prob=abs(np.sum(np.array(weights)[:,None]*np.exp(2j*np.pi*np.array(ns)[:,None]*t),axis=0))**2
    a.plot(t,prob,c=color,lw=1.3,label=label)
a.set(xlabel='Vacuum shift in phase periods',ylabel='Return probability',ylim=(-.04,1.04),title='What a coherent state can retain');a.legend(frameon=False,fontsize=6.7)
u=np.linspace(-3.5,27.6,110);obs=json.loads((root/'inputs/fourform/parent-scales.json').read_text())['rho_eV4']
b.plot(u,4*u-np.log10(2*obs),c=blue)
for e,label in zip(q['canonical_mesh'],['Weak scale','Planck scale','1 meV']):
    x=np.log10(e['mu_eV']);y=np.log10(e['minimum_slope_over_charge_for_uniform_observed_tolerance'])
    b.plot(x,y,'o',color=red,ms=3.8);b.annotate(label,(x,y),xytext=(-3,5 if label!='Planck scale' else -10),textcoords='offset points',ha='right' if label=='Planck scale' else 'left',fontsize=6.5)
b.set(xlabel='Microscopic input in eV, log₁₀',ylabel='Minimum slope / charge, log₁₀',title='Resolving a vacuum-density step')
b.set_ylim(-13,132);save(fig,'phase')

fig,(a,b)=panels();sky=result('sky');e=sky['main']['extra_velocities_and_survey_offsets']
rows=json.loads((root/'inputs/fourform/measurements.json').read_text())['supernovae']
ra=np.array([s['ra'] for s in rows]);dec=np.array([s['dec'] for s in rows]);alpha=np.radians(ra);delta=np.radians(dec)
x=np.deg2rad(e['axis_center_ra_deg']);y=np.deg2rad(e['axis_center_dec_deg'])
mu=abs(np.cos(delta)*np.cos(y)*np.cos(alpha-x)+np.sin(delta)*np.sin(y))
radius=np.deg2rad(sky['main']['angular_radius_upper_deg'])
tr=(mu-radius>=.25)&(mu+radius<=.55);po=(mu-radius>=.78)
assert int(sum(tr))==e['intermediate_count'] and int(sum(po))==e['polar_count']
for mask,label,color,s in [(~(tr|po),'Other',light,6),(tr,'Intermediate',blue,11),(po,'Polar',red,17)]:
    a.scatter(ra[mask],dec[mask],s=s,color=color,label=label,edgecolor='none')
a.set(xlabel='Right ascension (degrees)',ylabel='Declination (degrees)',xlim=(365,-5),ylim=(-90,90),title='The least discrepant sky cell')
a.legend(loc='lower left',frameon=False,fontsize=6.2,ncol=2,handlelength=.7,columnspacing=.8)
v=e['measured_difference_mag'];err=e['standard_error_mag'];bound=e['minimum_predicted_difference_mag']
b.errorbar(v,1,xerr=1.96*err,fmt='o',c=blue,ms=5,capsize=4,label='95% measurement interval')
b.plot([bound,3.55],[0,0],c=red,lw=2.2);b.plot(bound,0,'|',color=red,ms=10);b.annotate('',xy=(3.67,0),xytext=(3.45,0),arrowprops={'arrowstyle':'->','color':red})
b.set_yticks([0,1],labels=['Product lower bound','Observed']);b.set(xlim=(-.28,3.72),ylim=(-.55,1.58),xlabel='Intermediate minus polar residual (mag)',title='A directional signal the sky lacks')
b.text(.12,1.2,'95% interval',color=blue,fontsize=7);b.grid(axis='x',alpha=.16)
save(fig,'sky')
