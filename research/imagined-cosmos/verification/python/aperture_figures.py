"""Manuscript figures generated from the archived causal-response calculations."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({'svg.hashsalt':'ricci-aperture-v1','font.family':'DejaVu Sans','font.size':9,
                     'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#223544'})
ink,ocean,rust='#23384b','#14746c','#a34c3a'
def figure():
    return plt.subplots(figsize=(6.25,2.55),layout='constrained')
def save(f,p,title):
    f.savefig(p,format='svg',metadata={'Date':None,'Title':title},bbox_inches='tight')
    plt.close(f)
    p.write_text('\n'.join(line.rstrip() for line in p.read_text().splitlines())+'\n')
def render(out):
    v=Path(__file__).resolve().parents[1]
    def get(name):return json.loads((v/'results'/('aperture-'+name+'.json')).read_text())
    h=get('horizon')
    f,(a,b)=plt.subplots(1,2,figsize=(6.35,2.32),layout='constrained')
    for k,col,ls,label in [('eternal',ocean,'-','Sustained acceleration'),('transition',rust,'--','Decelerating future')]:
        data=h[k]['rows']
        n=np.r_[0,[q['log_scale'] for q in data]]
        w=np.r_[-2/3,[q['w'] for q in data]]
        a.plot(n,w,ls,color=col,label=label,lw=1.7)
        b.plot(n,np.r_[0,[q['conformal_distance'] for q in data]],ls,color=col,lw=1.7)
    a.axhline(-1/3,color=ink,lw=.6,ls=':');a.set(xlim=(0,2),xlabel='Expansion since today, ln(a)',ylabel='Pressure / energy density')
    a.legend(frameon=False,fontsize=6.5,loc='center right')
    b.axhline(2,color=ocean,lw=.7,ls=':');b.set(xlabel='Expansion since today, ln(a)',ylabel='Light travel in units of c/H₀',yscale='symlog',ylim=(-.04,40))
    save(f,out/'aperture-horizon.svg','Identical pasts with finite and unlimited future light travel')
    f,a=figure();x=np.linspace(0,18,401)
    a.plot(x,1-np.sinc(x/np.pi),color=rust,label='Uniform exposure')
    a.plot(x,1-np.sinc(x/(2*np.pi))**2,color=ocean,label='Triangular exposure',lw=2)
    a.axhline(1,ls=':',c=ink,lw=.8);a.set(xlabel='Mode frequency × exposure duration',ylabel='Response / static response',ylim=(-.04,1.32))
    a.scatter([1.5*np.pi]*2,[1+1/(1.5*np.pi),1-np.sinc(.75)**2],color=[rust,ocean],s=22)
    a.legend(fontsize=7,frameon=False,loc='lower right');save(f,out/'aperture-exposure.svg','A finite triangular exposure bounds each positive spectral mode')
    f,a=figure();p=get('projection')['field_solves']
    for i,col,label in [(0,ocean,'Central asymmetric source'),(2,ink,'Central flattened source'),(3,rust,'Outward-rising source')]:
        points=[v for v in p if v['source']==i and v['s_over_K']==3.]
        a.plot([v['radius'] for v in points],[v['detector_minus_resolvent'] for v in points],'o-',c=col,label=label)
    a.axhline(0,c=ink,lw=.7);a.set(xlabel='Aperture radius / static-patch radius',ylabel='Source minus smoothed source');a.legend(fontsize=7,frameon=False)
    save(f,out/'aperture-projection.svg','Source ordering controls the sign for distinct projected apertures')
    f,a=figure();d=get('jeans');inp=json.loads((v/'inputs/aperture-e325.json').read_text());r=np.array(d['radii_kpc'])
    a.errorbar(r,d['measured_velocities'],[q['stat_sigma_km_s'] for q in inp['rows']],fmt='.',mec='none',ms=3.3,color='#485f70',ecolor='#afb9c0',elinewidth=.6,alpha=.9,label='MUSE, reported 1σ')
    idx=np.argsort(r);a.plot(r[idx],np.array(d['local_predictions_km_s'])[idx],color=ocean,lw=1.6,label='Isotropic control')
    a.axvline(inp["ring_kpc"],c=rust,ls='--',lw=.9,label='Einstein ring');a.set(xlabel='Projected radius (kpc)',ylabel='Stellar dispersion (km/s)');a.legend(frameon=False,fontsize=7)
    save(f,out/'aperture-velocities.svg','Published E325 kinematics and the circularized Jeans control')
    f,a=figure();rows=get('escape')['one_sided_deterministic_vcap_design']
    a.plot([q['tracer_radius_kpc'] for q in rows],[q['max_total_escape_upper_km_s'] for q in rows],'o-',color=ocean)
    a.axhline(800,ls='--',color=ink,lw=.7);a.set(xscale='log',xlabel='Outer radius with mapped interior mass (kpc)',ylabel='Allowable escape ceiling (km/s)');a.grid(axis='y',alpha=.15)
    save(f,out/'aperture-escape.svg','Conditional maximum escape-speed bound for a positive Ricci aperture')
    f,a=figure();rows=get('dust')['tests']
    for s,col in ((.4,rust),(1.,ocean),(4.,ink)):
        ss=[q for q in rows if not q['prepared'] and q['mass2_over_H2']==s]
        a.plot([q['Ht'] for q in ss],[q['scalar_response'] for q in ss],'o-',c=col,label='m²/H² = '+str(s))
    t=np.linspace(0,4,200);a.plot(t,np.exp(-3*t),'--',color='0.45',label='Prepared dust mode')
    a.set(xlabel='Elapsed time in Hubble units',ylabel='Curvature response / initial source',ylim=(-.03,1.05));a.legend(frameon=False,fontsize=7)
    save(f,out/'aperture-dust.svg','A shared eigenvalue does not prescribe the initial gravitational state')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();render(a.output)
