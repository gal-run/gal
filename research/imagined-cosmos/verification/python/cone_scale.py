"""Check whether the independently normalized local conformal anomaly sets late de Sitter curvature."""
from pathlib import Path
from fractions import Fraction
import json
import mpmath as m
from scipy import constants
V=Path(__file__).resolve().parents[1]
def main():
    m.mp.dps=180
    # SI inputs are fixed before the cosmological benchmark is used.
    v=m.mpf;h=v('6.62607015e-34');joule_per_eV=v('1.602176634e-19')
    c=v('299792458');G=v('6.67430e-11');hbar=h/(2*m.pi)
    M=m.sqrt(hbar*c**5/(8*m.pi*G))/joule_per_eV
    a=Fraction(4,360)+45*Fraction(11,720)+12*Fraction(31,180)
    assert a==Fraction(1991,720)
    mpg=v('3.0856775814913673e22')
    H=(v('67.4')*1000/mpg)*m.sqrt(v('.685'))*hbar/joule_per_eV
    rho=3*M**2*H**2
    # The second route uses SI accelerations directly, and the full dimensionful trace.
    M2=(constants.physical_constants['Planck mass'][0]*constants.c**2)/constants.electron_volt/(8*float(m.pi))**.5
    assert abs(float(M)/M2-1)<2e-5
    sources={'anomaly':'10.1103/PhysRevD.63.083504','heat_kernel':'10.1016/0550-3213(79)90516-9',
             'species':'10.1103/PhysRevD.77.045027','cosmological_benchmark':'10.1051/0004-6361/201833910',
             'SI':'https://physics.nist.gov/cuu/Constants/'}
    cases={}
    for tag,coef in [('one_scalar',Fraction(1,360)),('photon',Fraction(31,180)),('free_SM_UV',a)]:
        av=v(coef.numerator)/coef.denominator
        ga=av/(8*m.pi**2);Hplus=M/m.sqrt(ga)
        # Newton's constant in energy units G_N = 1/(8 pi Mbar^2).
        Gn=G*joule_per_eV**2/(hbar*c**5)
        direct=m.sqrt(m.pi/(av*Gn))
        assert m.almosteq(Hplus, direct)
        branches={}
        for label,f in [('negative_one',-1),('zero',0),('one',1),('double',2),('particle_threshold',None)]:
            shift=(v('100e9')**4 if f is None else f*rho)
            V0=shift/3;root=m.sqrt(M**4-4*ga*V0)
            lo=2*V0/(M**2+root);hi=(M**2+root)/(2*ga)
            def trace(x):return 12*M*M*x-4*shift-24*av*x*x/(16*m.pi**2)
            for x in (lo,hi):
                assert abs(trace(x))<v('1e-165')*max(abs(12*M*M*x),abs(4*shift),1)
            branches[label]={'small_H2_relative_observed':float(lo/H**2),'large_H2_relative_zero':float(hi/Hplus**2),
                'large_fractional_change':m.nstr((hi-Hplus**2)/Hplus**2,22),'response_low':float(M**2/(M**2-2*ga*lo)),
                'low_de_Sitter':bool(lo>=0)}
        cases[tag]=dict(a=str(coef),H_eV=float(Hplus),H_over_target=float(Hplus/H),tidal_ratio=float((Hplus/H)**2),
            anomaly_fraction_at_target=float(ga*H**2/M**2),branches=branches)
    req=8*m.pi**2*(M/H)**2
    out=dict(inputs={'G_SI':str(G),'h_SI':str(h),'c_SI':str(c),'J_per_eV':str(joule_per_eV),'Mpc_m':str(mpg),
        'cosmological_benchmark_H0_km_s_Mpc':67.4,'benchmark_OmegaLambda':.685,'real_scalars':4,'Weyl_fermions':45,'vectors':12},
        Mbar_eV=float(M),H_target_eV=float(H),rho_target_eV4=float(rho),required_a=float(req),
        required_scalar_species=float(360*req),species_cutoff_over_H_scalar=float(M/m.sqrt(360*req)/H),
        photon_a_units=float(req/(v(31)/180)),cases=cases,sources=sources,
        domain='Maximally symmetric 4D vacuum, conformal matter, effective semiclassical trace. The UV SM count is a free-field benchmark; the high branch is outside a controlled observed late-time EFT.')
    (V/'results/cone-scale.json').write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('SCALE',float(M),float(H),float(rho),float(req),cases['free_SM_UV']['H_over_target'],cases['free_SM_UV']['anomaly_fraction_at_target'])
if __name__=='__main__':main()
