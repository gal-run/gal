"""Publication figures from the archived data and numerical results."""
from pathlib import Path
import json,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm
V=Path(__file__).resolve().parents[1]
def data(n):return json.loads((V/n).read_text())
INK,TEAL,CLAY,GOLD='#172d40','#007777','#ae4935','#966417'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'legend.fontsize':6.8,
    'axes.spines.top':False,'axes.spines.right':False,'svg.hashsalt':'finite-wave-observations','svg.fonttype':'path'})
def panels():return plt.subplots(1,2,figsize=(6.05,2.35),layout='constrained')
def save(f,folder,name):
    target=folder/('finite-'+name+'.svg')
    f.savefig(target,bbox_inches='tight',metadata={'Date':None,'Title':name})
    plt.close(f);target.write_text('\n'.join(l.rstrip() for l in target.read_text().splitlines())+'\n')
def main(folder):
    q=data('results/finite-fit.json')['models'];s=data('results/finite-sources.json');c=data('results/finite-cold.json')
    p=data('inputs/finite-plik-tt.json');e=np.array(p['ell_effective']);df=e*(e+1)/(2*np.pi);d=df*np.array(p['cl_uK2'])
    f,(a,b)=panels()
    for g,name,col in [('gr','GR',INK),('zero','Zero scalar seed',TEAL),('ext_field_attr','External-field seed',CLAY)]:
        eg=q[g]['EG']['0.555'];a.plot(eg['k'],eg['eg'],color=col,lw=.9,label=name)
    a.axhspan(.31,.42,color=GOLD,alpha=.12);a.set(xlabel=r'$k$ [$h$ Mpc$^{-1}$]',ylabel=r'$E_G(k,z=0.555)$')
    a.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1.0),ncol=2,columnspacing=.7,handlelength=1.3)
    for mode,name,col in [('zero','Zero scalar seed',TEAL),('ext_field_attr','External-field seed',CLAY)]:
        xx=[.08,.10,.12];b.plot(xx,[q[mode]['wigglez'][str(x)]['chi2']-q['gr']['wigglez'][str(x)]['chi2'] for x in xx],'o-',color=col,label=name)
    b.axhline(9,color=INK,lw=.7,ls=':');b.set(xlabel=r'Maximum band center [$h$ Mpc$^{-1}$]',ylabel=r'$\chi^2_{\rm scalar}-\chi^2_{\rm GR}$',xticks=[.08,.1,.12]);b.legend(frameon=False)
    save(f,folder,'galaxies')
    f,(a,b)=panels()
    for ax,style,title in [(a,'refined','All photon sources'),(b,'no-late-isw','Late potential term removed')]:
        ax.errorbar(e,d,yerr=df*np.sqrt(np.diag(p['covariance'])),color='0.63',fmt='.',ms=1.4,lw=.55,zorder=0)
        for g,col,label in [('gr',INK,'GR'),('ext_field_attr',TEAL,'Rolling field')]:
            row=s[g+'-'+style]['planck']['cl_lensed'];v=np.array(row['bandpower'])*row['amplitude']
            ax.plot(e,df*v,color=col,lw=1,label=label)
        ax.set(xlabel=r'Multipole $\ell$',title=title,xlim=(25,805));ax.ticklabel_format(axis='y',useMathText=True,scilimits=(0,0));ax.legend(frameon=False)
    a.set_ylabel(r'$D_\ell^{TT}$ [$\mu$K$^2$]');save(f,folder,'temperature')
    f,(a,b)=panels()
    for k,col in [(30,CLAY),(100,GOLD),(300,TEAL)]:
        seq=[r for r in c['dust'] if r['k']==k];a.loglog([r['epsilon'] for r in seq],[abs(r['velocity_frac']) for r in seq],'o-',ms=2.8,color=col,label='q = '+str(k))
    a.set(xlabel=r'$\epsilon=-C$',ylabel='Fractional matter velocity difference');a.legend(frameon=False)
    rho=2.514514329236688e-11
    for mode,name,col in [('zero','Zero seed',TEAL),('ext_field_attr','External seed',CLAY)]:
        pairs=[(v['epsilon'],v['planck']) for v in c['samples'].values() if v['mode']==mode and v['solver_ok']]
        pairs.append((.1,s[mode+'-refined']['planck']['cl_lensed']['chi2']));pairs.sort()
        b.loglog([2*x*rho for x,y in pairs],[y for x,y in pairs],'o-',ms=2.5,color=col,label=name)
    b.axhline(c['matched_gr']['planck'],color=INK,ls=':',lw=1,label='GR')
    b.set(xlabel=r'Vacuum shift to endpoint [eV$^4$]',ylabel=r'Planck TT $\chi^2$');b.legend(frameon=False)
    save(f,folder,'cold')
    f,(a,b)=panels()
    n=3;braid=np.array([1.,2.,3.]);Q=np.outer(braid,braid);H=Q+.8*(np.eye(n)-Q/np.trace(Q))
    upper=np.linalg.eigvalsh(Q);ctrl=np.linalg.eigvalsh(H)
    for ax,vals,title,col in [(a,upper,'Three independent screening currents',TEAL),(b,ctrl,'Two transverse kinetic terms',CLAY)]:
        ax.axhline(0,color=INK,lw=.7);ax.bar([1,2,3],vals,color=col,width=.48);ax.scatter([1,2,3],vals,color=INK,s=10)
        ax.set(title=title,xticks=[1,2,3],xlabel='Kinetic eigenmode',ylim=(-.6,15))
    a.set_ylabel('Homogeneous kinetic eigenvalue');save(f,folder,'rank')
if __name__=='__main__':main(Path(sys.argv[1]))
