"""Explicit proper-momentum cutoff, analytic missing ultraviolet tail and endpoint-identical local completions."""
import numpy as np
from scipy.integrate import quad
from phase_matrix import Phase,save,reference
def main():
    results={}
    for o in ("normal","inverted"):
        m=Phase(o);s=m.shift+.001;d=m.scale;x=m.cos;B=m.B*(1-x)
        lam=m.roots(x,s);value=m.gap(x,s);table=[]
        def integrand(t):
            return t*np.log1p(B/d**3/np.prod(t+lam))
        for n in (4,16,64,256,1024):
            v=d*d/(16*np.pi**2)*quad(integrand,0,n,epsabs=1e-22,epsrel=2e-11,limit=180)[0]
            tail=B/(16*np.pi**2*n*d)
            assert 0<value-v<tail
            table.append([n,v,(value-v)/tail])
        assert table[-1][-1]>.995
        lab=m.gap(x,s);labforce=-np.sin(m.theta)*m.derivative_x(x,s)
        def pet(t):return m.gap(np.cos(t),s)/reference()
        def correction(t):return (np.cos(t)-x)**2
        e=1e-5;assert correction(m.theta)<1e-24
        slope=(correction(m.theta+e)-correction(m.theta-e))/(2*e);assert abs(slope)<1e-9
        shift=correction(np.pi)-correction(0.)
        results[o]=dict(radial_cutoff_in_units_of_spectral_span=table,target=value,
                        same_lab_height=lab,same_lab_force=labforce,barrier_change_for_unit_quadratic_in_reference=shift)
        print("REGULATOR",o,table[-1],shift)
    save("cutoff",results)
if __name__=="__main__":main()
