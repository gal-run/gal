"""Cumulative paper figures for the charged-dust comparison."""
import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mixed_dust import growth_matrix
V=Path(__file__).resolve().parents[1]
TEAL,INK,CLAY,GOLD='#00796b','#243951','#b04a30','#a97716'
plt.rcParams.update({'font.size':8,'legend.fontsize':7,'svg.hashsalt':'charged-dust-research',
                     'axes.spines.top':False,'axes.spines.right':False})
def finish(f,folder,slug,title):
    file=folder/('charged-'+slug+'.svg')
    f.savefig(file,bbox_inches='tight',metadata={'Date':None,'Title':title})
    plt.close(f);file.write_text('\n'.join(l.rstrip() for l in file.read_text().splitlines())+'\n')
def panels():return plt.subplots(1,2,figsize=(6.05,2.23),layout='constrained')
def main(folder):
    f0=json.loads((V/'results/charged-fraction.json').read_text())
    f,(a,b)=panels();m=np.linspace(0,5.3,180)
    for q,color in [(.25,CLAY),(.5,TEAL),(.95,INK)]:
        a.plot(m,1-m/(4*q),color=color,label=f'Final slope {q:g}')
    for s,color in [(.1,CLAY),(.30,TEAL)]:
        b.plot(m,1-m/(4*(.25-s)),color=color,label=f'Scalar fraction {s:.0%}')
    for ax in [a,b]:
        ax.axhline(0,color='0.48',lw=.8);ax.set_xlim(0,5.3);ax.set_xlabel('Geometric dust density / late density')
        ax.set_ylabel('Normalized kinetic term');ax.legend(frameon=False)
    a.set_ylim(-2,1.4);b.set_yscale('symlog',linthresh=1);finish(f,folder,'matter','The sign of the scalar kinetic term selects the matter fraction')
    f,(a,b)=panels();samples=f0['samples']
    a.semilogx([i['h'] for i in samples],[i['velocity'] for i in samples],color=TEAL)
    a.axhline(f0['velocity_pole'],color=CLAY,ls=':',label='Action singularity')
    a.set(xlabel='Expansion rate / late rate',ylabel='Scalar velocity in action units');a.legend(frameon=False)
    for name,col,style in [('dust',INK,'-'),('shift',GOLD,'--'),('transfer',TEAL,'-.')]:
        pts=[x for x in f0['histories'][name]['points'] if -1.1<=x['N']<=1.2]
        b.plot([v['N'] for v in pts],[100*(v['h']/np.sqrt(1+(3/7)*np.exp(-3*v['N']))-1) for v in pts],color=col,ls=style,label={'dust':'Reference','shift':'Constant shift','transfer':'Vacuum release'}[name])
    b.axvspan(-.4,-.2,color='0.86',alpha=.7);b.set(xlabel='Log scale factor',ylabel='Expansion change (%)');b.legend(frameon=False)
    finish(f,folder,'vacuum','The velocity boundary and equal-charge vacuum trajectories')
    f,(a,b)=panels();h=np.geomspace(1,100,200);z=.15*(h+1)-.1/(h+1)
    a.semilogx(h,.7*(1+z/((5*h-3)/2-z)),color=TEAL,label='30% scalar')
    a.axhline(1,color=INK,ls='--',label='General relativity');a.set(xlabel='Expansion rate / late rate',ylabel='Relative clustering source');a.legend(frameon=False)
    wig=json.loads((V/'inputs/charged-wigglez.json').read_text());zz=np.asarray(wig['redshifts'])
    for mode,col,ls in [('GR',INK,'--'),('scalar',TEAL,'-')]:
        xx=np.unique(np.r_[zz,np.linspace(min(zz),max(zz),110)])
        yy=growth_matrix(xx,mode)@np.array(f0['fits'][mode]['initial_conditions'])
        b.plot(xx,yy,color=col,ls=ls,label='GR fit' if mode=='GR' else 'Scalar fit')
    b.errorbar(zz,wig['fsigma8'],np.sqrt(np.diag(wig['covariance_times_1000'])*.001),fmt='o',color=CLAY,ms=3.5,capsize=2,label='WiggleZ')
    b.set(xlabel='Cosmological redshift',ylabel=r'Growth $f\sigma_8$');b.legend(frameon=False)
    finish(f,folder,'growth','A common expansion history and a weak late-time growth contrast')
    f,ax=plt.subplots(figsize=(5.8,2.15),layout='constrained')
    for tag,col,lab,shape in [('24x32',TEAL,'0.22 fm','o'),('32x48',CLAY,'0.15 fm','s')]:
        x,n,dn=np.loadtxt(V/'inputs'/('fig10_left_nI_'+tag+'_MS_0.dat')).T
        ax.errorbar(x,n,yerr=dn,fmt=shape,ms=4,capsize=2,label=lab,color=col)
    ax.axvline(.5,color=INK,lw=1,ls=':',label='Condensate onset')
    ax.axhline(0,color='0.5',lw=.7);ax.set(xlabel=r'Quark isospin potential $\mu_I/m_\pi$',ylabel=r'Charge density $n_I/m_\pi^3$')
    ax.legend(frameon=False,ncol=3);finish(f,folder,'isospin','Finite-isospin QCD tests the sign of an equilibrium clock')
if __name__=='__main__':main(Path(sys.argv[1]))
