"""Six figures from the registered scalar-cone, material-turnaround and causal-range experiments."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
V=Path(__file__).resolve().parents[1]
def read(name):return json.loads((V/'results'/('core-'+name+'.json')).read_bytes())
teal='#006c72';red='#ac482f';ink='#243b50';ochre='#8a681c';grey='#9aa4a9'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'legend.fontsize':7,'svg.hashsalt':'material-cone-v1','axes.spines.top':False,'axes.spines.right':False})
def panels():return plt.subplots(1,2,figsize=(6.55,2.15),layout='constrained')
def finish(f,d,n):
    p=d/('core-'+n+'.svg');f.savefig(p,metadata={'Date':None},bbox_inches='tight',pad_inches=.05);plt.close(f)
    p.write_text('\n'.join(l.rstrip() for l in p.read_text().splitlines())+'\n')
def main(d):
    d.mkdir(parents=True,exist_ok=True);sims=read('simulations');f,ax=panels()
    for a,key,color,name in zip(ax,['2e-08','0.002'],[teal,red],['Cold clock','Intermediate width']):
        q=sims['fine-'+key+'-1-constrained']['last'];j=q['worst_angular_state']
        e=float(key);t=j['t'];p=j['p'];v=j['v'];u=j['u'];dr=j['shear'];m=j['m']
        rad=e/(3*v*(p+e)**2)*((dr-4*(p+e)*t)**2+m*(1+2*u*u)+12*e*t*(1-e*t)-2*(2.3)*e)
        th=np.linspace(0,90,140);a.plot(th,rad*np.cos(th*np.pi/180)**2+q['ct']*np.sin(th*np.pi/180)**2,color=color,lw=2)
        a.axhline(0,color=ink,lw=.7);a.set(title=name,xlabel='Angle to local current [degrees]',ylabel='Characteristic discriminant',xticks=[0,30,60,90])
    finish(f,d,'cone')
    f,ax=panels()
    for a,e,col,name in zip(ax,['2e-08','0.002'],[teal,red],['Cold clock','Intermediate width']):
        sz=[.5,1.,2.,4.];v=[sims[f'fine-{e}-{s:g}-constrained']['last']['a'] for s in sz]
        a.plot(sz,v,'o-',ms=4,color=col,label='Finite region');a.axhline(sims['control-'+e+'-uniform']['last']['a'],color=ink,ls='--',label='Uniform solution')
        a.set(xlabel='Core radius / scalar travel radius',ylabel='External scale factor at first loss',title=name,xticks=sz);a.legend(frameon=False)
    finish(f,d,'sizes')
    f,ax=panels();sky=read('sky')['rows'];st=read('statistics')['rows']
    for model,c,lab in [('cold',teal,'Cold'),('bridge',red,'Intermediate')]:
        ss=[r for r in st if r['model']==model and r['tag']=='reference' and r['gaussian_sigma_over_R']==1]
        ax[0].semilogy([r['size'] for r in ss],[abs(r['cases']['0.2-joint']['center_sigma'][0]) for r in ss],'o-',ms=3,color=c,label=lab)
        ss=[r for r in sky if r['model']==model and r['kind']=='smooth' and r['z']==0]
        ax[1].semilogy([r['R_Mpc'] for r in ss],[r['current_to_rms_component'] for r in ss],'o-',ms=3,color=c,label=lab)
    ax[0].axhline(1,color=grey,ls=':');ax[0].set(xlabel='Core radius / scalar travel radius',ylabel='First curvature contrast / sky RMS')
    ax[1].set(xlabel='Gaussian smoothing radius [Mpc]',ylabel='Required current / component RMS');ax[0].legend(frameon=False)
    finish(f,d,'sky')
    f,ax=panels();turn=read('turnaround');dust=read('dust');base=read('threshold-recheck')
    a=ax[0];sz=[.5,1,2];pt=[sum(next(q['interval'] for q in base if q['width']==2e-8 and q['size']==s))/2 for s in sz]
    a.plot(sz,pt,'o',color=teal,label='Cold, finite width');a.axhline(dust['multiple'],color=ink,ls='--',label='Exact dust limit');a.set(ylim=(157.48,157.9),xlabel='Core radius / scalar travel radius',ylabel='Curvature / reference curvature',xticks=sz);a.legend(frameon=False)
    a=ax[1];r=np.linspace(.6,1.3);a.plot(r,turn['Hstar_km_s_Mpc']*r*(1-np.sqrt(.6*2e-8)),color=teal,label='Cold');a.plot(r,turn['Hstar_km_s_Mpc']*r*(1-np.sqrt(.6*.002)),color=red,ls='--',label='Intermediate')
    a.axvspan(.93,.99,color=grey,alpha=.28,label='Measured radius (1σ)');a.set(xlabel='Material turnaround radius [Mpc]',ylabel='Required relative speed [km/s]');a.legend(frameon=False)
    finish(f,d,'matter')
    f,ax=panels();frame=read('frame');a=ax[0]
    x=np.linspace(0,.5,101);a.fill_between(x,0,1-2*x,color=teal,alpha=.20);a.plot(x,1-2*x,color=teal,lw=2)
    a.set(xlabel='Normalized |flux| / target speed',ylabel='Normalized |pressure difference| / speed²',xlim=(0,.52),ylim=(0,1.03));a.text(.07,.30,'Both roots below target',fontsize=7,color=ink)
    a=ax[1];z=frame['precision'];a.semilogy([q['resolved_bins'] for q in z],[q['sigma_normalized_flux'] for q in z],'o-',color=teal,label='Flux / enthalpy')
    a.semilogy([q['resolved_bins'] for q in z],[q['sigma_normalized_pressure_difference'] for q in z],'s-',color=red,label='Pressure difference / enthalpy')
    a.set(xlabel='Resolved radial bins',ylabel='Required 1σ uncertainty',xticks=[1,10,30]);a.legend(frameon=False);finish(f,d,'frame')
    f,ax=panels();rays=read('lightcone')['rows'];prof=read('optics')['rows']
    for a,(e,model,col,name) in zip(ax,[(2e-8,'cold',teal,'Cold clock'),(.002,'bridge',red,'Intermediate width')]):
        p=next(row for row in prof if row['n']==512 and row['model']==model);z=p['observed_z']
        a.plot(z,np.array(p['unprofiled_moduli'])*1e3,'o-',ms=3,color=col,label='Matched shape')
        a.plot(z,np.array(p['profiled_moduli'])*1e3,'s--',ms=2.6,color=ink,label='Fitted GR shape');a.axhline(0,lw=.5,color=grey)
        a.set(title=name,xlabel='Observed source redshift',ylabel='Distance modulus difference [mmag]');a.ticklabel_format(axis='y',style='sci',scilimits=(-2,3))
    ax[1].legend(frameon=False);finish(f,d,'distance')
    f,ax=panels();reach=read('reach');p=reach['past']
    ax[0].semilogx([r[0] for r in p],[r[1] for r in p],color=ink,lw=2,label='Both histories');ax[0].semilogx([r[0] for r in p],[r[2] for r in p],'o',color=teal,ms=4)
    ax[0].set(xlabel='Observed redshift',ylabel='Past comoving distance × H*/c');ax[0].legend(frameon=False)
    rows=reach['future'];x=[0]+[r['log_a'] for r in rows]
    ax[1].plot(x,[0]+[r['vacuum'] for r in rows],color=teal,label='Constant vacuum');ax[1].plot(x,[0]+[r['dustlike'] for r in rows],color=red,label='Future dilution')
    ax[1].set(yscale='symlog',ylim=(0,150),xlabel='Future log scale factor',ylabel='Future photon reach × H*/c');ax[1].legend(frameon=False)
    finish(f,d,'reach')
if __name__=='__main__':main(Path(sys.argv[1]))
