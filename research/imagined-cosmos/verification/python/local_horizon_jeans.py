"""Leading source-free de Sitter potential, checked in two time variables and
by an independent high-precision Taylor recurrence. The kinetic and spatial
derivative masses are distinct EFT coefficients."""
from pathlib import Path
import math,json
import mpmath as mp
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
ROOT=Path(__file__).resolve().parents[1]

def transfer(g):
    sol=solve_ivp(lambda x,y:(y[1],4*g*g*(1-x*x)*y[0]),(1,0),(1.,0.),method='DOP853',rtol=4e-13,atol=1e-14,dense_output=True)
    assert sol.success
    return sol
def series(g):
    mp.mp.dps=90
    gg=mp.mpf(str(g));coeff=[mp.mpf(1),mp.mpf(0)]
    for n in range(400):
        a=coeff[n-1] if n>=1 else 0
        b=coeff[n-2] if n>=2 else 0
        coeff.append(4*gg**2*(2*a-b)/((n+2)*(n+1)))
    assert sum(map(abs,coeff[-12:]))<mp.mpf('1e-45')
    return mp.fsum(coeff)
def main():
    par=json.loads((ROOT/'inputs/local-horizon-physical.json').read_text())
    ew=json.loads((ROOT/'results/local-horizon-shear.json').read_text())['electroweak']
    H=ew['target_H_eV'];c=ew['required_c'];mpl=par['reduced_Planck_mass_GeV_rounded']*1e9
    M=(4*c*mpl**2*H**2)**.25
    kj=M*M/(math.sqrt(2)*mpl)
    bar=4*H*mpl**2/M**2
    g10=brentq(lambda g:transfer(g).y[0,-1]-1.1,.01,1,xtol=2e-14)
    rows=[]
    for g in [0,.05,.2,g10,.5,1,2,5,10,20]:
        sol=transfer(g)
        def eom(s,y):
            x=math.exp(-s)
            return [y[1],-3*y[1]-(2+4*g*g*(x**4-x**2))*y[0]]
        n=np.linspace(0,8,81)
        actual=solve_ivp(eom,(0,8),[1,-1],method='DOP853',rtol=6e-13,atol=2e-16,dense_output=True)
        assert actual.success
        expected=np.exp(-n)*sol.sol(np.exp(-n))[0]
        err=float(np.max(abs(actual.sol(n)[0]/expected-1)))
        val=sol.y[0,-1];sr=series(g)
        rel=abs(float(sr)/val-1)
        assert err<8e-10 and rel<9e-12
        assert math.log(val)<=g*g+1e-11 and val>=1+g*g-1e-11
        rows.append(dict(g=g,relative_transfer=val,N_chart_max_error=err,series_relative_error=rel))
    # At enormous g a rigorous comparison on 1/4<=p/kJ<=3/4 replaces
    # stepping across an exponentially growing solution in machine arithmetic.
    gnat=M/bar
    en=dict(kinetic_GeV=M/1e9,zero_wavenumber_eV=kj,inverse_wavenumber_cm=100*1.973269804e-7/kj,
            full_Jeans_wavelength_cm=100*2*math.pi*1.973269804e-7/kj,
            derivative_mass_eV_at_one_Hubble_rate=bar,derivative_mass_eV_at_ten_percent=g10*bar,
            g_at_ten_percent=g10,equal_mass_flat_Jeans_growth_days=par['hbar_eV_s']/(H*gnat)/86400,
            equal_mass_Gamma_over_H=gnat,equal_mass_lower_bound_log_transfer=gnat*math.sqrt(7)/4-math.log(2))
    result=dict(scope='Leading ghost-condensate gravitational sector, exact momentary de Sitter, unsourced potential, pure a^-1 entry state. Wavelength is 2pi/k_J, a turnover, not a measured fifth force. No nonlinear amplitude prediction.',benchmarks=en,transfer=rows)
    (ROOT/'results/local-horizon-jeans.json').write_text(json.dumps(result,indent=2)+'\n')
    print('JEANS',json.dumps(en));print('REPLAY',max(q['series_relative_error'] for q in rows),max(q['N_chart_max_error'] for q in rows))
if __name__=='__main__':
    main()
