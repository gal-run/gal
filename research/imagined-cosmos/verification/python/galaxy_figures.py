"""Publication plots for the local velocity, vacuum response and causal horizon experiments."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
V=Path(__file__).resolve().parents[1]
def read(tag):return json.loads((V/'results'/('flow-'+tag+'.json')).read_bytes())
T='#006c72';R='#a8432d';I='#263c50';G='#9da6ac';O='#84661d'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'legend.fontsize':7,'svg.hashsalt':'cosmos-galaxy-causal','axes.spines.top':False,'axes.spines.right':False})
def panels():return plt.subplots(1,2,figsize=(6.55,2.17),layout='constrained')
def save(f,d,n):
    p=d/('flow-'+n+'.svg');f.savefig(p,metadata={'Date':None},bbox_inches='tight',pad_inches=.05);plt.close(f)
    p.write_text('\n'.join(l.rstrip() for l in p.read_text().splitlines())+'\n')
def main(d):
    d.mkdir(exist_ok=True,parents=True)
    o=read('score');base=o['variants'][0];f,ax=panels()
    rr=np.array(read('gr')['radius']);families=read('gr')['rows']+read('clock')['rows']+read('fine')['rows']
    curve={}
    for fam,co,name in [('GR',I,'Dust + constant vacuum'),('clock',T,'Rolling scalar')]:
        z=base['full'][fam][0];row=next(y for y in families if all(y.get(k)==v for k,v in z['model'].items()));curve[fam]=np.array(row['v'])
        m=(rr>=.48)&(rr<=3.2);ax[0].plot(rr[m],curve[fam][m],color=co,lw=1.8,label=name)
    # Data in a common published frame, with line-of-sight projection removed only for display.
    rows=[s for s in json.loads((V/'inputs/core-local-catalog.json').read_bytes())['rows'] if s['VLG_km_s'] is not None]
    for s in rows:
        ra,dec=np.deg2rad([s['RA_deg'],s['Dec_deg']]);a,b=np.deg2rad([10.6847,41.269]);q=np.sin(b)*np.sin(dec)+np.cos(b)*np.cos(dec)*np.cos(ra-a)
        dist=s['D_MW_Mpc'];sep=.55*.77;r=np.sqrt(dist**2+sep**2-2*dist*sep*q);P=(dist-sep*q)/r
        ax[0].errorbar(r,s['VLG_km_s']/P,xerr=s['sigma_D_Mpc']*abs(P),yerr=s['sigma_v_km_s']/abs(P),fmt='.',ms=3,color=G,alpha=.83,lw=.6,zorder=0)
    ax[0].axhline(0,lw=.55,color=G);ax[0].set(xlabel='Barycentric radius [Mpc]',ylabel='Radial velocity [km/s]');ax[0].legend(frameon=False,loc='upper left')
    labels=['Baseline','Centre 0.50','Centre 0.60','Fixed frame','Volume','Tidal field','Modulus']
    for j,z in enumerate(o['variants']):
        v=z['summary'];ax[1].errorbar(v['GR_minus_clock'],j,xerr=2*v['paired_se'],fmt='o',color=I if not j else T,ms=4,lw=1)
    ax[1].axvline(0,color=G,lw=.7);ax[1].set(yticks=range(7),yticklabels=labels,xlabel='Predictive log score, GR minus scalar');ax[1].invert_yaxis();save(f,d,'catalogue')
    f,ax=panels();g=read('groups')['external']
    for h,mark,c in [('M101','o',T),('NGC4258','s',O)]:
        a=[z for z in g if z['host']==h];ax[0].scatter([z['R'] for z in a],[z['minor'] for z in a],marker=mark,label=h,s=16,color=c)
        ax[1].scatter([z['R'] for z in a],[z['major'] for z in a],marker=mark,s=16,color=c)
    for a,name in zip(ax,['Minor-attractor conversion','Major-attractor conversion']):
        use=(rr>=.48)&(rr<=3.5)
        for lab,col in [('GR',I),('clock',T)]:a.plot(rr[use],curve[lab][use],color=col,lw=1,ls='-' if lab=='GR' else '--')
        a.set(title=name,xlabel='Group-centric radius [Mpc]',ylabel='Inferred radial velocity [km/s]',ylim=(-100,490))
    ax[0].legend(frameon=False);save(f,d,'external')
    f,ax=panels();x=np.linspace(0,2.35,300);S=x*(x-1)*(x-2)*(3*x+2)/4
    ax[0].axhline(0,color=G,lw=.7);ax[0].plot(x,S,color=I,lw=1.7);ax[0].scatter([0,1,2],[0]*3,c=[I,R,T],s=25)
    ax[0].set(xlabel='Curvature in units of the input scale',ylabel='Vacuum source, 2f − Rf′')
    x=np.geomspace(.05,100,250);ax[1].semilogx(x,1+1/(3*x),color=T,lw=1.7);ax[1].axhline(1,color=I,lw=.9,ls='--');ax[1].set(xlabel='Scalar mass squared / curvature',ylabel='Response / tensor-gravity response',ylim=(.75,8))
    save(f,d,'curvature')
    f,ax=panels();h=read('horizon');x=np.linspace(0,35,280);k=h['k']
    ax[0].plot(x,np.log1p(k*x)/k,color=I,label='Unlimited');from scipy.interpolate import PchipInterpolator
    z=h['curves'];ax[0].plot(x,PchipInterpolator([q['log_a'] for q in z],[q['B'] for q in z])(x),color=T,label='Finite');ax[0].axhline(h['finite_reach'],color=T,lw=.8,ls='--')
    ax[0].axhline(5,color=G,lw=.8,ls=':');ax[0].set(xlabel='Logarithm of future scale factor',ylabel='Photon distance [c/H₀]');ax[0].legend(frameon=False)
    s=read('holography')['dust'];ax[1].plot([q['fraction'] for q in s],[q['Hinf'] for q in s],'o-',color=T,label='Asymptotic rate');ax[1].plot([q['fraction'] for q in s],[q['H0'] for q in s],'s--',ms=3,color=I,label='Current rate');ax[1].set(xlabel='Chosen current horizon energy fraction',ylabel='Expansion rate [km/s/Mpc]');ax[1].legend(frameon=False)
    save(f,d,'future')
    f,ax=panels();z=np.geomspace(.1,1.5,250);u=1/z;Iu=(u*np.hypot(1,u)+np.arcsinh(u)+u*u)/2
    ax[0].semilogy(z,np.exp(-Iu),color=T,lw=1.7,label='Exact discrepancy');ax[0].semilogy(z,np.exp(-u*u),color=O,ls='--',lw=1,label='Exponential bound')
    ax[0].axhline(np.spacing(1.),color=G,lw=.9,ls=':');ax[0].set(xlabel='Initial radius / vacuum radius',ylabel='Fractional horizon discrepancy',ylim=(1e-46,2));ax[0].legend(frameon=False,loc='lower right')
    z=np.linspace(.1,4.5,220);u=1/z;Iu=(u*np.hypot(1,u)+np.arcsinh(u)+u*u)/2
    ax[1].plot(z,z,color=O,ls='--',lw=1.3,label='Local radius');ax[1].plot(z,-z*np.expm1(-Iu),color=T,lw=1.8,label='True event horizon');ax[1].axhline(1,color=G,lw=.8,ls=':');ax[1].set(xlabel='Evolving local radius / vacuum radius',ylabel='Radius / vacuum radius');ax[1].legend(frameon=False)
    save(f,d,'memory')

if __name__=='__main__':main(Path(sys.argv[1]))
