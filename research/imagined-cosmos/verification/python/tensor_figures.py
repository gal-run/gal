"""Manuscript figures generated from the archived causal-response calculations."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({'svg.hashsalt':'tensor-residue-v1','font.family':'DejaVu Sans','font.size':9,
                     'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#223544'})
ink,ocean,rust='#23384b','#14746c','#a34c3a'
def figure():
    return plt.subplots(figsize=(6.25,2.55),layout='constrained')
def save(f,p,title):
    f.savefig(p,format='svg',metadata={'Date':None,'Title':title},bbox_inches='tight')
    plt.close(f)
    p.write_text('\n'.join(line.rstrip() for line in p.read_text().splitlines())+'\n')
def render(out):
    root=Path(__file__).resolve().parents[1]/'results'
    def get(key):return json.loads((root/('tensor-'+key+'.json')).read_text())
    f,ax=figure();data=get('projection')['independent_ward_comparisons']
    v=np.array([q['trace_half_tadpole_plus_bubble'] for q in data])*1000
    t=np.array([q['tensor_24pi2_step'] for q in data])*1000
    ax.plot([0,8],[0,8],lw=1,color=ink,alpha=.65)
    ax.scatter(v,t,s=36,color=ocean,zorder=3)
    for a,b,q in zip(v,t,data):
        ax.annotate('d = '+str(q['masses'][0]),(a,b),xytext=(6,-11 if a>6 else 5),textcoords='offset points',fontsize=7)
    ax.set(xlabel='Scalar projection × 1000',ylabel='Tensor projection × 1000',xlim=(0,8),ylim=(0,8));ax.grid(alpha=.12)
    save(f,out/'tensor-ward.svg','The same exceptional curvature response from two independent projections')
    f,ax=figure();rows=get('modes')['controls']
    y=[r['normalized_max_difference'] for r in rows]
    for d,marker,col in ((.12,'o',ocean),(1.75,'s',rust)):
        sub=[r for r in rows if r['d']==d]
        ax.scatter([r['p']+(.025 if r['k']>1 else -.025) for r in sub],[r['normalized_max_difference'] for r in sub],s=23,marker=marker,c=col,label='Effective mass²/H² = '+str(d))
    ax.set(yscale='log',xlabel='Prepared shear exponent p',ylabel='Scaled absolute discrepancy',ylim=(max(min(y)/2,1e-17),max(y)*4));ax.grid(axis='y',alpha=.16);ax.legend(fontsize=7,frameon=False)
    save(f,out/'tensor-modes.svg','Finite-time retarded tensor kernel versus direct anisotropic mode evolution')
    f,ax=figure();r=get('response')['studies'][0];A=next(z['scalar_endpoint'] for z in r['rows'] if z['case']=='unit contact')
    L=np.linspace(-2,0,201)
    for b,label,color in [(0,'Negative massless weight',rust),(-A/2,'Double massless pole',ink),(-A,'Additional pole',ocean)]:
        # Enclosure bounds the difference from the drawn local line by <2.2e-122.
        ax.plot(L,A+(L+2)*b,label=label,c=color,lw=1.5)
    z=next(z for z in r['rows'] if z.get('b')==-A and z['case']=='unit contact')
    ax.scatter([z['L']],[0],facecolors='white',edgecolors=ocean,zorder=5,s=38);ax.axhline(0,color=ink,lw=.6)
    ax.set(xlabel='Tensor eigenvalue L',ylabel='Reduced inverse response');ax.legend(frameon=False,fontsize=7,loc='upper left');ax.grid(alpha=.10)
    save(f,out/'tensor-pole.svg','An independent Weyl coefficient moves the negative-weight gravitational pole')
    f,ax=figure();rows=get('exchange')['optimizations']
    for eps,col in [(.0001,ink),(.02,ocean),(.12,rust)]:
        bounds=[r for r in rows if r['trace_allowance']==eps];a=np.geomspace(.1,1000,240)
        ax.plot(a,1-3*(1+2/a)*eps,c=col,lw=1,label='Trace allowance '+str(eps));ax.scatter([r['x_over_K'] for r in bounds],[r['lp_minimum'] for r in bounds],c=col,s=16)
    ax.set(xscale='log',xlabel='Spectral momentum squared / background curvature',ylabel='Minimum vacuum response');ax.legend(fontsize=7,frameon=False);ax.grid(alpha=.12)
    save(f,out/'tensor-window.svg','Positive mixtures saturate a finite-momentum exchange inequality')
    f,ax=figure();rows=get('ricci')['radial_controls'];mass=[r['scalar_mass_squared_over_K'] for r in rows]
    ax.plot(mass,[r['normalized_trace_overlap'] for r in rows],c=ocean,label='Exact harmonic response',lw=1.5)
    ax.scatter(mass,[r['radial_cell_solves'][-1] for r in rows],s=40,edgecolors=rust,facecolors='white',label='2048-cell field solution',zorder=4)
    ax.axhline(1,c=ink,lw=.9,ls='--',label='Uniform vacuum response')
    ax.set(xscale='log',xlabel='Scalar mass squared / background curvature',ylabel='Curvature per unit source',ylim=(-.04,1.06));ax.legend(frameon=False,fontsize=7,loc='center left');ax.grid(alpha=.12)
    save(f,out/'tensor-ricci.svg','A measurement inside matter bounds the curvature response to uniform vacuum energy')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);render(p.parse_args().directory)
