"""Rebuild the three figures for the constraint and expansion tests from saved results."""
from pathlib import Path
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

V=Path(__file__).resolve().parents[1]
COLORS=['#205674','#AE492E','#447848']
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,
                     'svg.fonttype':'none','svg.hashsalt':'cosmos-constrained-v1','axes.linewidth':.7})
def read(path):return json.loads((V/path).read_text())
def finish(fig,target):
    fig.savefig(target,format='svg',metadata={'Date':None},bbox_inches='tight')
    plt.close(fig)
    # Matplotlib leaves trailing blanks in multiline SVG paths. Newlines already
    # separate their coordinates, so normalize the serialized text for Git.
    target.write_text("\n".join(line.rstrip() for line in target.read_text().splitlines())+"\n")
def lenses(path):
    r=read('results/constrained-lensing.json')
    data=read('inputs/constrained-act-curves.json')['populations']
    fig,axs=plt.subplots(1,2,figsize=(7.05,2.7),sharey=True)
    ymax=max(max(r['points']['simulation']['density']) for r in data.values())
    for ax,pop,z in zip(axs,['LOWZ','CMASS'],[.316,.555]):
        curve=data[pop]['points']['simulation'];ax.fill_between(curve['E_G'],curve['density'],color='#DAE2E5')
        for j,(kind,name) in enumerate([('lcdm','Constant vacuum'),('horizon','Constrained horizon')]):
            lo,m,hi=r['models'][kind][pop]['projected_q16_50_84'];height=ymax*(1.18-.10*j)
            ax.plot([lo,hi],[height,height],lw=2.3,color=COLORS[j])
            ax.scatter([m],[height],s=19,color=COLORS[j],zorder=5)
        ax.set(xlim=(.18,.71),ylim=(0,1.30*ymax),xlabel=r'Lensing-to-growth ratio  $E_G$',title=f'{pop}    z = {z:.3f}')
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    axs[0].set_ylabel('Published density')
    handles=[Patch(facecolor='#DAE2E5',label='ACT and BOSS measurement'),
             Line2D([],[],c=COLORS[0],marker='o',ms=3,label='Constant vacuum'),
             Line2D([],[],c=COLORS[1],marker='o',ms=3,label='Constrained horizon')]
    fig.legend(handles=handles,loc='lower center',ncol=3,frameon=False,fontsize=8)
    fig.tight_layout(pad=.9,rect=(0,.11,1,1))
    finish(fig,path/'constrained-lensing.svg')
def matter(path):
    data=read('results/constrained-matter.json')
    fig,ax=plt.subplots(figsize=(6.4,2.75))
    r=data['results'];x=[a['sigma'] for a in r]
    ax.plot(x,[100*a['accuracy'] for a in r],'-o',lw=1.8,ms=3,color=COLORS[0],label='Correct model, optimal rule')
    ax.plot(x,[100*.5*sum(a['at_least_ten_to_one']) for a in r],'-s',lw=1.5,ms=3,color=COLORS[1],label='Correct model at odds ≥ 10 to 1')
    ax.axvline(data['largest_sigma_for_90percent_classification'],color='#777',ls=':',lw=1)
    ax.axhline(90,color='#aaa',ls=':',lw=.8)
    ax.set(xlim=(-.003,.155),ylim=(0,100),xlabel=r'Independent measurement error  $\sigma(\Omega_m)$',ylabel='Expected fraction (%)')
    ax.legend(frameon=False,loc='upper right',fontsize=8)
    fig.tight_layout(pad=.7);finish(fig,path/'constrained-matter.svg')
def ringing(path):
    d=read('results/constrained-ringing.json')
    r=d['observation'];fig,(a,b)=plt.subplots(1,2,figsize=(7.2,2.8))
    z=np.array(r['z_cmb']);y=np.array(r['shape_residual_mag'])
    # Plot a relative intercept solely for display; the contrast uses the covariance.
    y=y-y[np.isin(z,r['z_high'])].mean()
    from local_horizon_pantheon import read_data
    _,cov=read_data()
    j=np.isin(z,r['z_high']); proj=np.eye(len(z))-np.ones((len(z),1))@(j/j.sum())[None,:]
    errors=np.sqrt(np.diag(proj@cov@proj.T))
    a.errorbar(z,y,yerr=errors,fmt='.',ms=3,color='#adb3b6',ecolor='#c4c9ca',elinewidth=.6)
    for group,col in [('z_low',COLORS[0]),('z_high',COLORS[1])]:
        ix=np.isin(z,r[group]);a.scatter(z[ix],y[ix],s=17,color=col)
        a.hlines(y[ix].mean(),min(z[ix]),max(z[ix]),lw=1.5,color=col)
    a.set(xlabel='CMB-frame redshift',ylabel='Relative magnitude residual',title='Pantheon distances')
    eps=np.logspace(-3,-.72,180);w=eps*(2+eps);h=eps*(2-eps)
    for M,col in zip([0,10,100,1000],['#86969b',COLORS[0],COLORS[1],COLORS[2]]):
        lim=3*(2+np.maximum(2/w**2+(6+M)/w+M/2,2/h**2));b.loglog(100*eps,lim,c=col,lw=1.3,label=str(M))
    b.axvline(100*r['common_observer_min_excursion'],c='#222',ls=':',lw=1.1)
    b.set(xlabel='Required horizon excursion (%)',ylabel='Maximum coupling  c',title='Expanding completed descents')
    b.legend(title='Dust ceiling',ncol=2,fontsize=7,title_fontsize=7,frameon=False)
    fig.tight_layout(pad=.9,w_pad=1.5);finish(fig,path/'constrained-ringing.svg')
if __name__=='__main__':
    target=Path(sys.argv[1]);target.mkdir(parents=True,exist_ok=True)
    for draw in [lenses,matter,ringing]:draw(target)
