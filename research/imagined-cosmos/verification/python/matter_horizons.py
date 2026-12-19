"""How much does the second horizon constrain vacuum curvature in Schwarzschild–de Sitter spacetime?"""
from pathlib import Path
import json
import mpmath as mp
from scipy.constants import c,parsec,hbar,Boltzmann
from matter_horizon import GM_SUN

ROOT=Path(__file__).resolve().parents[1]
def roots(mu,lam):
    # In units u=r sqrt(Lambda), both horizons are positive roots of u^3-3u+6mu sqrt(Lambda).
    z=3*mu*mp.sqrt(lam);assert 0<z<1
    angle=mp.asin(z)
    b=2*mp.sin(angle/3)/mp.sqrt(lam)
    d=2*mp.cos((mp.pi/2+angle)/3)/mp.sqrt(lam)
    D=b*b+b*d+d*d
    assert abs(3/(D*lam)-1)<mp.mpf('1e-60')
    assert abs(b*d*(b+d)/(2*D*mu)-1)<mp.mpf('1e-60')
    # Independent bisections bracket each zero on opposite sides of the maximum of f.
    def zero(a,b):
        for _ in range(325):
            m=(a+b)/2
            if mp.sign(poly(a))*mp.sign(poly(m))<=0:b=m
            else:a=m
        return (a+b)/2
    def poly(x):return x**3-3*x+2*z
    r1,r2=zero(mp.mpf(0),mp.mpf(1)),zero(mp.mpf(1),mp.mpf(2))
    assert abs(r1/(b*mp.sqrt(lam))-1)<mp.mpf('1e-54') and abs(r2/(d*mp.sqrt(lam))-1)<mp.mpf('1e-54')
    return b,d
def run():
    mp.mp.dps=85
    data=json.loads((ROOT/'inputs/matter-observations.json').read_text());p=data['planck']
    H=mp.mpf(str(p['H0'][0]))*1000/(mp.mpf(str(parsec))*10**6)
    lam=3*mp.mpf(str(p['OmegaLambda'][0]))*H**2/c**2
    critical=c**2/(3*mp.sqrt(lam)*GM_SUN)
    holes=[]
    for name,m in [('Sgr A*',data['s2']['mass_million'][0]*1e6),('M87*',data['calibrations']['M87_mass_billion_solar'][0]*1e9)]:
        mu=mp.mpf(str(m))*mp.mpf(str(GM_SUN))/c**2
        b,d=roots(mu,lam)
        kb=(1-lam*b*b)/(2*b);kc=(lam*d*d-1)/(2*d)
        ratio=kb/kc;reconstructed=ratio-1+mp.sqrt(ratio**2-ratio+1)
        assert abs(reconstructed/(d/b)-1)<mp.mpf('1e-60')
        holes.append(dict(Tb_kelvin=float(hbar*c*kb/(2*mp.pi*Boltzmann)),Tc_kelvin=float(hbar*c*kc/(2*mp.pi*Boltzmann)),temperature_ratio=float(ratio),name=name,mass_over_critical=float(m/critical),r_b_m=float(b),r_c_m=float(d),
                          fractional_black_horizon_shift=float(b/(2*mu)-1),fractional_cosmic_horizon_shift=float(d*mp.sqrt(lam/3)-1)))
    near=[]
    for eps in map(mp.mpf,('0.01','0.001','0.000001','0.0000000001')):
        mu=mp.mpf(1);l=(1-eps)/(9*mu**2);b,d=roots(mu,l)
        expected=2*mp.sqrt(3)*mu*mp.sqrt(eps)
        near.append(dict(one_minus_9Lambda_mu2=float(eps),r_b_over_mu=float(b),r_c_over_mu=float(d),gap_over_asymptote=float((d-b)/expected)))
    return dict(critical_mass_solar=float(critical),holes=holes,near_coalescence=near,
                qualifications="Ideal spherical vacuum with positive constant Lambda and isolated mass. Two distinct areal horizon radii identify Lambda. The cosmological event horizon is a global surface and these two radii have not been observed together. The numerical examples use a cosmological benchmark as input.")
if __name__=="__main__":print(json.dumps(run(),indent=2))
