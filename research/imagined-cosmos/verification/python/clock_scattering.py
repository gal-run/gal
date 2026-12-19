"""Canonical scalar amplitude, separate proper energies and momenta, and absolute-scale control."""
import itertools,json
import numpy as np
import mpmath as mp
from scipy.integrate import cumulative_trapezoid
from clock_lapse import grid,PAIRS,state,V
# Reduced Planck mass in eV and conversion of a comoving inverse Mpc to eV (hbar=c=1).
M=2.435e27
INVMPC=6.394931914e-30
def vertices():
    mp.mp.dps=65;worst=mp.mpf(0);polar=mp.mpf(0);quarter=mp.mpf(0);rng=np.random.default_rng(61723)
    for _ in range(64):
        u,x,B,A=[mp.mpf(str(v)) for v in (rng.uniform(1.01,21),rng.uniform(-.94,.94),rng.uniform(.13,2),rng.uniform(-4,7))]
        k=mp.sqrt(u);s=mp.sqrt(1-x*x);p=[mp.matrix(q) for q in ([1,0,0,k],[1,0,0,-k],[-1,-k*s,0,-k*x],[-1,k*s,0,k*x])]
        def dot(a,b):return sum(a[i]*b[i] for i in (1,2,3))
        def box(a):return a[0]**2-dot(a,a)
        def C(i,j,k):return sum((A*a[0]*b[0]-B*dot(a,b))*box(c) for a,b,c in ((i,j,k),(j,k,i),(k,i,j)))
        amp=0
        for i,j,k,l in [(0,1,2,3),(0,2,1,3),(0,3,1,2)]:
            q=p[i]+p[j];amp+=C(p[i],p[j],-q)*C(p[k],p[l],q)/(q[0]**2-dot(q,q)/u)
        analytic=4*B*u**3*(1-x*x)*(2*A+2*B-B*u)
        worst=max(worst,abs(amp-analytic)/max(1,abs(analytic)))
        for terms in ([a[0]*b[0]*c[0]*box(d) for a,b,c,d in itertools.permutations(p)],
                      [a[0]*dot(b,c)*box(d) for a,b,c,d in itertools.permutations(p)]):quarter=max(quarter,abs(sum(terms)))
        # Polarization contractions for circular helicity, outgoing polarizations conjugated.
        ev=[mp.matrix(v)/mp.sqrt(2) for v in ([1,1j,0],[-1,1j,0],[x,-1j,-s],[-x,-1j,s])]
        t=[v*v.T for v in ev];con=lambda a,b:mp.trace(a*b) if hasattr(mp,'trace') else sum((a*b)[i,i] for i in range(3))
        a=sum(con(t[i],t[j])*con(t[k],t[l]) for i,j,k,l in [(0,1,2,3),(0,2,1,3),(0,3,1,2)])
        polar=max(polar,abs(a-(1+((1+x)/2)**4+((1-x)/2)**4)))
    assert max(worst,quarter,polar)<mp.mpf('1e-54'),(worst,quarter,polar)
    return dict(samples=64,scalar_relative=float(worst),quartic_abs=float(quarter),tensor_abs=float(polar))
def window_bounds(m):
    z=np.load(V/'inputs/clock-windows'/(m+'.npz'));k=z['k'];pw=state(m,k,'smooth');raw=z['kernel']
    windows=np.concatenate([np.einsum('obtk,kt->obk',raw,pw).reshape(-1,len(k)),
                            np.einsum('btk,kt->bk',z['lens_kernel'],pw)],axis=0)
    density=np.abs(windows)*(k/.05)**-.035
    integral=cumulative_trapezoid(density,np.log(k),axis=-1,initial=0);integral/=integral[:,-1,None]
    bands=np.array([[np.exp(np.interp(p,row,np.log(k))) for p in (.005,.5,.995)] for row in integral])
    return {s:[float(x[:,0].min()),float(x[:,2].max())] for s,x in zip(['TT','EE','absolute_TE','lensing'],np.split(bands,[91,182,273]))}
def scales(m):
    q=np.load(V/'inputs/clock-background'/(m+'.npz'));st=json.loads(str(q['stats']));b=dict(zip(q['bg_names'],q['background'].T));H=b['H']*INVMPC;h=b['H']/(st['H0']*np.sqrt(st['L']));a=1/(1+q['z']);j=st['j0']/a**3
    t=(h-1)/j;e=st['eps'];r=2*e*t**2/st['s'];v=2*st['s']*(1-r);D=b['D'];cs2=b['cs2'];u=1/cs2
    AB=b['braiding'];Z=h*h*D/(v*v);Kvv=-1/(16*e*t**3);ind=3*(1-h)*Kvv+1.5*(AB*h/v)**2
    zdiff=float(abs(Z/ind-1).max());assert zdiff<2e-6,zdiff
    B=AB/(M*H*H*D**1.5);factor=(1-r)/r-u
    LE=(6*np.pi*cs2**1.5/(B*B*u**3*abs(factor)))**(1/6);LP=LE/np.sqrt(cs2)
    bounds=window_bounds(m);rows=[]
    # Principal local scattering amplitude requires energies above H. Look separately at modes on either side.
    for i in np.unique(np.r_[np.arange(0,len(a),5),[abs(q['z']-z).argmin() for z in [0,.55,1.5,10,100,st['zstar']]]]):
        intervals={}
        for key,(lo,hi) in bounds.items():
            momentum=np.array([lo,hi])*INVMPC/a[i];energy=momentum*np.sqrt(cs2[i])
            intervals[key]=dict(momentum_eV=momentum.tolist(),sound_energy_over_H=(energy/H[i]).tolist(),threshold_over_pmax=float(LP[i]/momentum[-1]))
        rows.append(dict(z=float(q['z'][i]),r=float(r[i]),D=float(D[i]),cs2=float(cs2[i]),Z=float(Z[i]),amp_B_eV_m3=float(B[i]),
            signed_cancellation_fraction=float(factor[i]/max((1-r[i])/r[i],u[i])),H_eV=float(H[i]),energy_threshold_eV=float(LE[i]),momentum_threshold_eV=float(LP[i]),
            threshold_over_H=float(LE[i]/H[i]),windows=intervals))
    return dict(rows=rows,k_bounds=bounds,independent_Z_rel=zdiff)
def small_width():
    # Independent Friedmann, braiding and Bellini-Sawicki sound-speed expression in high precision.
    mp.mp.dps=95;s=mp.mpf('.3');j0=mp.mpf('.42862369549');R0=mp.mpf('0.00012196')
    def calc(e,a):
        j=lambda x:j0/x**3;R=lambda x:R0/x**4
        h=lambda x:mp.sqrt(1+j(x)+R(x)*j(x)/(j(x)+2*e))
        tr=lambda x:(h(x)-1)/j(x)
        ab=lambda x:2*(s/(2*tr(x))-e*tr(x))/h(x)
        H=h(a);alpha=ab(a);D=3*(alpha/2)**2*(j(a)/e+2);r=2*e*tr(a)**2/s
        material=3*((1-s)*j(a)+4*R(a)/3)/H**2
        num=(2-alpha)*(-a*mp.diff(h,a)/H+alpha/2)+a*mp.diff(ab,a)-material
        c2=num/D;assert c2>0
        # H in units of Hstar, M=1. All unit factors cancel in the log slopes.
        B=alpha/(H**2*D**mp.mpf('1.5'));u=1/c2
        LE=(6*mp.pi*c2**mp.mpf('1.5')/(B**2*u**3*abs((1-r)/r-u)))**(mp.mpf(1)/6)
        return LE,LE/mp.sqrt(c2),c2
    rows=[]
    for a in [mp.mpf(1),mp.mpf('.4'),mp.mpf('.001')]:
        x,y=calc(mp.mpf('1e-22'),a),calc(mp.mpf('1e-28'),a)
        slopes=[float(mp.log(b/d)/mp.log(mp.mpf('1e-6'))) for b,d in zip(y,x)]
        assert max(abs(i-j) for i,j in zip(slopes,[5/12,-1/12,1]))<1e-9
        rows.append(dict(a=float(a),energy_slope=slopes[0],momentum_slope=slopes[1],cs2_slope=slopes[2]))
    return rows
def family():
    # Fixed M and physical vacuum density T*Hstar^2; the dimensional functions in the Lagrangian change.
    e=.002;s=.3;models=[]
    for lam in (.9999,1.,1.0001):
        T=lam**-2;t=(T-1+2*e)/(4*e);v=2*s-4*e*t*t;z=s/(2*t)-e*t
        Gs=3*z*z/(1-z)**2;Fs=z/(1-z)
        assert 0<v<2*s and 0<z<1 and Gs>0 and Fs>0
        models.append(dict(Hstar_multiplier=lam,T=T,fixed_physical_vacuum=lam*lam*T,asymptotic_t=t,v=v,
            braiding_half=z,Qs_over_M2=Gs,Fs_over_M2=Fs,tide_over_baseline=lam**2))
    return models
def main():
    a=dict(canonical_control=vertices(),small_width=small_width(),models={},absolute_scale=family(),cold_exponents=dict(energy=5/12,momentum=-1/12,sound_at_fixed_momentum=.5))
    for m in PAIRS:
        s=scales(m);a['models'][m]=s
        print('SCATTERING',m,s['independent_Z_rel'],s['rows'][0],flush=True)
    (V/'results/clock-scattering.json').write_text(json.dumps(a,allow_nan=False,separators=(',',':'))+'\n')
if __name__=='__main__':main()
