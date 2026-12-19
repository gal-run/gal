"""Regenerate the five publication figures from the archived model outputs."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
V=Path(__file__).resolve().parents[1]
ink='#20394c';terra='#a34632';teal='#006c72';gold='#866019'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'legend.fontsize':7,
                     'axes.spines.right':False,'axes.spines.top':False,'svg.hashsalt':'collapse-chart-v1'})
read=lambda n:json.loads((V/'results'/('collapse-'+n+'.json')).read_bytes())
def panel():return plt.subplots(1,2,figsize=(6.4,2.30),layout='constrained')
def save(f,d,n):
    path=d/('collapse-'+n+'.svg');f.savefig(path,metadata={'Date':None},bbox_inches='tight',pad_inches=.045);plt.close(f)
    path.write_text('\n'.join(s.rstrip() for s in path.read_text().splitlines())+'\n')
def main(d):
    d.mkdir(exist_ok=True,parents=True)
    r=read('chart')['families'];f,(a,b)=panel()
    h=np.linspace(-.20,1.55,380);A=np.maximum(1-h,0);ff=A**2*np.exp(-.25/np.maximum(A,1e-12))
    for l,c in [(-.35,terra),(0.,ink),(.35,teal)]:
        a.plot(h,l*ff,color=c,label=f'{l:+.2f}');q=r[f'0.002,{l:g}'];u=q['events'];dt=q['tau'][1]-q['tau'][0]
        b.plot([0,dt],[u[0]['a'],u[1]['a']],'o',ms=3,color=c)
        b.plot([dt,dt],[.331,u[1]['a']],color=c,lw=.8,ls=':')
    a.axvline(1,color=gold,ls=':');a.set(xlabel=r'Expansion $h=H/H_*$',ylabel='Added Hamiltonian density');a.legend(title='Coefficient',frameon=False,ncol=1)
    b.set(xlabel=r'Elapsed proper time $H_*\,\Delta\tau$',ylabel='Scale factor at contact or halt',ylim=(.331,.355))
    save(f,d,'sheets')
    f,(a,b)=panel();family=read('family')
    for (name,row),col in zip(family.items(),[ink,terra,teal,gold]):
        q=row['rows'][:-1];x=-np.array([u['z'] for u in q]);a.semilogx(x,[u['F'] for u in q],'.-',color=col,label=name.capitalize())
        b.semilogx(x,[u['cs2'] for u in q],'.-',color=col)
    for ax in (a,b):ax.invert_xaxis();ax.set_xlabel(r'Distance from endpoint $-z$')
    a.set_ylabel(r'Gradient coefficient $\mathcal{F}_s$');a.legend(frameon=False,fontsize=6)
    b.set_ylabel(r'Squared sound speed $c_s^2$');save(f,d,'family')
    f,(a,b)=panel();r=read('return')['witnesses'];o=read('onset')
    for nm,c,label,sty in [('0.1',terra,'Broad','-'),('0.002',gold,'Intermediate','--'),('2e-08',teal,'Cold',':')]:
        q=r[nm];a.semilogx(q['x'],q['cs2'],sty,color=c,label=label)
    a.axhline(0,color=ink,lw=.65);a.set(xlim=(.21,9),ylim=(-.75,1),xlabel=r'$a/a_t$',ylabel=r'$c_s^2$');a.legend(frameon=False)
    ns=['0.1','0.002','2e-08'];b.bar(range(3),[-o[n]['OmegaK_if_critical'] for n in ns],color=[terra,gold,teal],width=.60)
    b.axhline(.0019,color=ink,ls=':',label='Planck + BAO 1σ width')
    b.set(yscale='log',xticks=[0,1,2],xticklabels=['Broad','Middle','Cold'],ylabel=r'Critical $|\Omega_K|$ at $a=1$');b.legend(frameon=False,fontsize=6)
    save(f,d,'cone')
    f,(a,b)=panel();mo=read('harmonics')['models']
    for ax,nm in [(a,'0.002'),(b,'2e-08')]:
        for q,c in zip(mo[nm],[gold,teal,terra]):
            x=np.array(q['curved']['a']);num=np.array(q['curved']['q']);den=np.array(q['flat']['q'])
            # Normalize inside each history by the magnitude of its initial condition; flat zeros do not create artificial spikes.
            ax.plot(x,abs(num)/abs(num[0]),color=c,label=f"{q['k_Mpc']:.3f}")
            ax.plot(x,abs(den)/abs(den[0]),'--',color=c,lw=.75)
        ax.set(xscale='log',yscale='log',xlabel='Scale factor, today = 1',ylabel='Charge transfer / initial value');ax.set_title('Intermediate width' if nm=='0.002' else 'Cold width',fontsize=8)
    a.legend(title='k [1/Mpc]',frameon=False,fontsize=6);save(f,d,'modes')
    f,(a,b)=panel();r=read('spheres')['profiles']
    for n,col,l in [('0.002',terra,'Intermediate'),('2e-08',teal,'Cold')]:
        q=r[n];a.plot(q['a'],q['h'],color=col,label=l);a.plot(q['a'],q['matter'],'--',color=col,lw=1)
    a.set(xlim=(.47,.742),ylim=(-.66,2.4),xlabel='Exterior scale factor',ylabel=r'Central expansion / $H_*$');a.axhline(0,color=ink,lw=.6);a.axhline(1,color=gold,lw=.6,ls=':');a.legend(frameon=False)
    q=r['0.002']
    for i,(col,l) in enumerate([(terra,'0.35 L'),(ink,'0.80 L'),(teal,'1.40 L')]):
        b.plot(q['a'],-100*np.array(q['balances'])[:,i],color=col,label=l)
    b.set(xlim=(.25,.742),xlabel='Exterior scale factor',ylabel='Inward charge / initial charge [%]');b.legend(frameon=False)
    save(f,d,'sphere')
if __name__=='__main__':main(Path(sys.argv[1]))
