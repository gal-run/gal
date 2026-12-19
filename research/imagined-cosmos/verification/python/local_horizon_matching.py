"""Renormalized matter determinant with independent metric and clock sources.
The Higgs radial component is one real bosonic degree of freedom. This check
does not stand in for all Standard Model thresholds or dynamical graviton loops.
"""
from pathlib import Path
import json
import mpmath as mp
ROOT=Path(__file__).resolve().parents[1]
def run():
    mp.mp.dps=80
    mass=mp.mpf(str(json.loads((ROOT/'inputs/local-horizon-physical.json').read_text())['higgs_pole_mass_GeV']))
    # x=m²/m_h², U is a dimensionless background clock invariant, and e is an
    # optional Higgs-clock portal for an explicit positive control.
    def pot(x,U,e):
        q=x+e*(U-1)
        return q*q*(mp.log(q)-mp.mpf('1.5'))/(64*mp.pi**2)
    rows=[]
    for x in map(mp.mpf,['.25','1','2','4']):
        radial=mp.quad(lambda k:k**3/(k*k+x)**3,[0,mp.sqrt(x),mp.inf])/(8*mp.pi**2)
        expected=1/(32*mp.pi**2*x)
        assert abs(radial/expected-1)<mp.mpf('1e-65')
        for e in map(mp.mpf,['0','.125']):
            mixed=mp.diff(lambda xx,u:pot(xx,u,e),(x,mp.mpf(1)),(2,1))
            assert abs(mixed-e*radial)<mp.mpf('1e-65')
            rows.append(dict(mass_squared_ratio=float(x),portal=float(e),third_derivative=float(radial),mixed_clock_threshold_derivative=float(mixed)))
    f=lambda x:pot(x,1,0)
    direct=f(2)-f(1)-mp.diff(f,1)-mp.diff(f,1,2)/2
    projected=mp.quad(lambda t:(2-t)**2/(64*mp.pi**2*t),[1,2])
    assert abs(direct/projected-1)<mp.mpf('1e-65')
    for a0,a1,a2 in [(2,3,-4),(-14,20,8)]:
        h=lambda x:f(x)+a0+a1*x+a2*x*x
        assert abs(h(2)-h(1)-mp.diff(h,1)-mp.diff(h,1,2)/2-direct)<mp.mpf('1e-70')
    output=dict(scope='One massive real mode, classical external metric, independently varied clock, renormalized flat-space determinant. The mass deformation is a counterfactual matching test, not an observed change.',rows=rows,finite_three_subtraction_residual_GeV4=float(mass**4*direct),direct_vs_radial_relative=float(abs(direct/projected-1)),clock_independent_at_minimal_coupling=True,finite_constant_unfixed=True)
    (ROOT/'results/local-horizon-matching.json').write_text(json.dumps(output,indent=2)+'\n')
    print('MATCH',json.dumps(output))
if __name__=='__main__':
    run()
