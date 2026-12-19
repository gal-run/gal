"""Rebuild the four figures from archived results of the particle and sky tests."""
import json
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parents[1]
def data(name):return json.loads((root/'results'/('chiral-'+name+'.json')).read_text())
blue='#205e72'; red='#a84632'; grey='#56636c'; gold='#b5791b'
plt.rcParams.update({'font.size':8,'axes.titlelocation':'left','svg.fonttype':'none','svg.hashsalt':'chiral-mode-202611',
                     'axes.spines.top':False,'axes.spines.right':False})
def canvas():return plt.subplots(1,2,figsize=(7.1,2.42),layout='constrained')
def save(fig,key):
    p=Path(sys.argv[1]).with_name('chiral-'+key+'.svg');fig.savefig(p,metadata={'Date':None})
    p.write_text('\n'.join(s.rstrip() for s in p.read_text().splitlines())+'\n')
    plt.close(fig)
s=data('harmonics'); current=next(k for k in s['cases'] if k['name']=='2026_published')
rows=current['sweep']; x=np.array([q['N'] for q in rows])
fig,(a,b)=canvas()
a.plot(x,[v['correction_over_lo'] for v in rows],c=red)
a.axhline(1,c=grey,ls='--',lw=.8);a.axvline(20,c=grey,lw=.7)
a.set(xlabel='Harmonic / copy count',ylabel='First correction / leading value',title='When the expansion loses order',yscale='log')
take=[v for v in rows if 115<=v['N']<=130]
for k,c,l in [('lo_over_observed',blue,'Leading order'),('nlo_over_observed',red,'Through first correction')]:
    b.plot([v['N'] for v in take],[v[k] for v in take],'-o',ms=2.5,c=c,label=l)
b.axhline(1,c=grey,lw=.8);b.set(xlabel='Number of identical sectors',ylabel='Width / cosmic density',title='A crossing that moves',yscale='log');b.legend(fontsize=6)
save(fig,'mode')
s=data('alignment');fig,(a,b)=canvas()
for row,c,lab in zip(s['scenarios'],[blue,red],['Measured mass ratio','Matched low-energy coupling']):
    vals=row['spectrum'];x=[v['N'] for v in vals]
    a.plot(x,[v['exact_over_LO'] for v in vals],c=c,label=lab)
    a.plot(x,[v['expanded_over_LO'] for v in vals],ls=':',c=c,lw=1)
    b.plot(x,[v['effective_log_slope'] for v in vals],c=c,label=lab)
    b.axhline(row['axis_fold_imaginary_angle'],c=c,lw=.7,ls=':')
a.set(title='Keeping the strange phase',xlabel='Harmonic',ylabel='Coefficient / two-flavour leading order',yscale='log');a.legend(fontsize=6)
b.axhline(row['two_flavour_strip'],ls='--',lw=.8,c=grey);b.set(xlabel='Harmonic',ylabel='Log decay per harmonic',title='The complex-angle fold',ylim=(.60,1.0))
save(fig,'strange')
s=data('cycles');fig,(a,b)=canvas();e=np.linspace(2/3+.0001,.9999,501)
r=(3*e+1)*(2*e+1)*(1-e)*(3*e-2)/((3*e-1)*(2*e-1)*(1+e)*(3*e+2))
a.plot(e,r,c=blue);a.axhline(1/9,c=red,ls='--',lw=.8);a.scatter([(1+np.sqrt(13))/6],[1/9],c=red,s=18)
a.set(title='A sharp bound on the potential',xlabel='Cycle amplitude e',ylabel='Minimum / maximum absolute curvature',ylim=(0,.128))
for e,c in [(.72,blue),(.8,gold),(.9,red)]:
    phase=np.linspace(0,np.pi,301);u=np.cos(phase);shape=(6-6*u*u-2*u/e)/(1+e*u)**2
    b.plot(phase/np.pi,(shape-shape.min())/(shape.max()-shape.min()),c=c,label=f'e = {e}')
b.set(title='One expanding or contracting half-cycle',xlabel='Cosmic phase / π',ylabel='Potential across its width');b.legend(fontsize=6)
save(fig,'cycle')
s=data('external');fig,(a,b)=canvas()
names=['Supernova fit','Galaxy threshold'];vals=[s['frozen']['cycle']['max_cosmological_z'],s['threshold']]
a.barh(range(2),vals,color=[blue,red]);a.set_yticks(range(2),names);a.invert_yaxis();a.set(xlabel='Cosmological redshift',title='How far can this cycle see?',xlim=(0,16.7))
for i,v in enumerate(vals):a.text(v+.15,i,f'{v:.2f}',va='center',fontsize=7)
labels=['Supernova fit','SN + galaxy fit','SN within Δχ²=25','Flat joint fit'];vals=[s['frozen']['cycle']['F_AP'],s['refitted_cycle']['SN_and_galaxy']['F_AP'],s['geometric_extrema']['max_F_with_sn_delta25'],s['refitted_flat']['F_AP']]
lo,hi=s['release_F_support'];b.axvspan(lo,hi,color='#dde8e8');b.plot([s['release_grid_peak_DM_DH'][0]/s['release_grid_peak_DM_DH'][1]]*2,[-.5,3.5],ls=':',c=grey,lw=1)
b.scatter(vals,range(4),c=[blue,blue,gold,red],s=20);b.set_yticks(range(4),labels);b.invert_yaxis();b.set(xlabel='Transverse / radial BAO distance',title='One ruler, two directions',xlim=(.8,7.0))
save(fig,'sky')
