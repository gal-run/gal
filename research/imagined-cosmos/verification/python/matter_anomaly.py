"""One conformal scalar's invariant vacuum trace in a black-hole exterior and de Sitter space."""
import json
from math import pi,sqrt
from pathlib import Path
from scipy.constants import G,hbar,c,parsec
import mpmath as mp
import sympy as sp
from matter_horizon import GM_SUN

ROOT=Path(__file__).resolve().parents[1]
def run():
    x=json.loads((ROOT/'inputs/matter-observations.json').read_text())
    Riem,Ric,Rsq=sp.symbols('Riem Ric Rsq')  # squared curvature invariants
    C2=Riem-2*Ric+Rsq/3;Euler=Riem-4*Ric+Rsq
    an=C2/120-Euler/360
    assert sp.simplify(an-(Riem-Ric)/180)==0
    lam,W=sp.symbols('Lambda W')
    on_shell=sp.simplify(an.subs({Riem:W+8*lam**2/3,Ric:4*lam**2,Rsq:16*lam**2}))
    assert sp.simplify(on_shell-(W/180-lam**2/135))==0
    p=x['planck'];H=p['H0'][0]*1000/(1e6*parsec);B=p['OmegaLambda'][0]*H**2
    L=3*B/c**2;lp2=hbar*G/c**3;X=lp2*B/c**2
    data=[]
    for name,mass in [('Sgr A*',x['s2']['mass_million'][0]*1e6),('M87*',x['calibrations']['M87_mass_billion_solar'][0]*1e9)]:
        rg=mass*GM_SUN/c**2
        weyl=48/(3**6*rg**4)
        trace_weyl=hbar*c*weyl/(2880*pi**2)
        delta=-8*pi*G*trace_weyl/c**4
        assert abs(delta/(-lp2*weyl/(360*pi))-1)<1e-14
        data.append(dict(name=name,r_over_rg=3.,matter_trace_Weyl_J_m3=trace_weyl,
                         induced_Ricci_scalar_Weyl_per_m2=delta,amplitude_over_background_Ricci=abs(delta)/(4*L)))
    at3=(lp2*48/(3**6*360*pi*4*L))**.25
    mp.mp.dps=85
    trial=mp.mpf(str(X));universe=360*mp.pi
    positive=mp.findroot(lambda y:y-y**2/(360*mp.pi),mp.mpf('1100'))
    assert abs(positive/universe-1)<mp.mpf('1e-70')
    low=2*trial/(1+mp.sqrt(1-4*trial/universe))
    return dict(normalization="T trace divided by hbar*c equals [(1/120)C^2-(1/360)Euler+b*Box R]/(16*pi^2). Box R vanishes on the evaluated background. Metric signature (-+++).",
                heat_kernel=str(sp.simplify(an)),einstein_trace=str(on_shell),lp2_m2=lp2,
                background_Ricci_per_m2=4*L,Schwarzschild_contribution=data,
                crossover_at_3rg=dict(rg_m=at3,mass_solar=at3*c**2/GM_SUN,mass_kg=at3*c**2/G,
                     planck_squared_over_rg_squared=lp2/at3**2,
                     independent_ratio=(lp2/(360*pi)*48/(3**6*at3**4))/(4*L)),
                de_sitter=dict(benchmark_X_H2tP2=X,positive_root_single_field=float(positive),N_required=360*pi/X,
                     positive_root_ratio_to_benchmark=float(positive/trial),one_field_fraction_at_cosmic_X=X/(360*pi),
                     low_branch_response_to_independent_source_at_zero=1.,
                     low_branch_relative_displacement_at_cosmic_source_first_order=X/(360*pi),
                     low_branch_with_cosmic_source=str(low),controlled_positive_root_for_one_field=False),
                limits="The trace fixes scalar curvature at first order, not the whole quantum stress or the tidal matrix. Massive fields, nonconformal couplings, unknown cosmological counterterms, different quantum states and a full quantum-gravity completion are distinct questions. The inferred mass is a sensitivity benchmark and does not identify an observed black hole.")
if __name__=="__main__":print(json.dumps(run(),indent=2))
