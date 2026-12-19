"""Manuscript figures generated from the archived causal-response calculations."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({'svg.hashsalt':'retarded-vacuum-v1','font.family':'DejaVu Sans','font.size':9,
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
    def get(key):
        return json.loads((root/('retarded-'+key+'.json')).read_text())
    res=get('response');nom=res['late_scale_comparison']
    f,ax=figure()
    selected=[(nom,ocean,'Late-scale benchmark'),(res['grid'][3],rust,'Planck-mass stress test, w = 0.9')]
    for row,color,label in selected:
        sample=sorted((float(x),y) for x,y in row['width_check'].items())
        sample+=[(row['pole_L'],0.),(float(row['trace_zero_L']),float(row['inverse_trace_endpoint']))]
        L,D=np.array(sorted(sample)).T
        p=2*L/(3+np.sqrt(9+4*L))
        ax.plot(p,D,lw=1,ms=3,marker='o',color=color,label=label)
        ax.scatter([row['pole_growth_efolds_inverse']],[0],s=44,facecolors='white',edgecolors=color,zorder=4)
    ax.axhline(0,color=ink,lw=.75);ax.set(yscale='symlog',ylim=(-120,3),xlabel='Homogeneous growth exponent p',ylabel='Inverse curvature response')
    ax.grid(axis='y',alpha=.14);ax.legend(frameon=False,fontsize=7,loc='lower right')
    save(f,out/'retarded-crossing.svg','A growing curvature disturbance crosses the zero of the inverse response')

    f,ax=figure();h=get('modes')['late_comparison_finite_history'];x=[r['past_efolds'] for r in h]
    ax.plot(x,[float(r['slow_atom_fraction_at_growth']) for r in h],'o-',color=ocean,label='Response to the growing perturbation')
    ax.plot(x,[float(r['variance_prepared_from_empty_IR_band']) for r in h],'s--',color=rust,label='Variance accumulated from an empty infrared band')
    ax.set(xscale='log',yscale='log',xlabel='Duration of preparation in expansion e-folds',ylabel='Fraction of stationary value',xticks=x,xticklabels=[str(i) for i in x],ylim=(8e-124,20))
    ax.legend(frameon=False,fontsize=7,loc='center');ax.grid(axis='y',alpha=.14)
    save(f,out/'retarded-memory.svg','An existing vacuum responds faster than its long waves accumulate')

    f,ax=figure();data=get('complex')['direct_complex_checks']
    for row in data:
        if not row['roots']:continue
        for q in row['roots']:
            ax.scatter(q['p_real'],q['p_imag'],c=ocean if q['p_imag']==0 else rust,s=28)
        q=row['roots'][0]
        if row['zeta'] in (.25,1.,10.,100.):
            ax.annotate('ζ = '+str(row['zeta']).replace('.0',''),(q['p_real'],q['p_imag']),xytext=(5,5),textcoords='offset points',fontsize=7,color=ink)
    ax.axhline(0,color=ink,lw=.6);ax.axvline(0,color=ink,lw=.6)
    ax.set(xlabel='Growth per e-fold,  Re(p)',ylabel='Oscillation per e-fold,  Im(p)',xlim=(-.08,4.6))
    ax.grid(alpha=.12)
    save(f,out/'retarded-poles.svg','A pair of real growing modes becomes an oscillatory instability')

    f,ax=figure();checks=get('flat')['coefficient_tests'];rows=[r for r in checks if r['case'] in ('zeta one','zeta ten','zeta 1e120','zeta 1e245')]
    x=np.array([np.log10(float(r['zeta'])) for r in rows]);y=np.array([np.log10(float(r['flat_doubling_time_in_reference_Hubble_units'])) for r in rows])
    ax.plot(x,y,'o-',color=ocean,ms=5);ax.set(xlabel='log₁₀ of the dimensionless curvature coefficient ζ',ylabel='log₁₀ of flat doubling time × H')
    ax.axhline(0,c=ink,lw=.6);ax.grid(alpha=.15)
    save(f,out/'retarded-flat.svg','The flat-space instability can become arbitrarily slow')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('directory',type=Path)
    render(parser.parse_args().directory)
