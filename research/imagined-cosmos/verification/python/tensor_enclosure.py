"""Directed bounds for the exceptional tensor endpoint via the scalar Ward value."""
import argparse
import json
from pathlib import Path
from flint import arb,ctx
from retarded_balls import at_state

def test(pair,source,label):
    d,t,k,c,s,R,reg,W,a=at_state(pair,source,'.78','.81','tensor',internal=True)
    C=t+4*c
    assert C<0
    # (t-cq)/(q+4)=-c+C/(q+4); continuum q>=9/4.
    low=(-c+C/(arb('2.25')+4))*W;hi=-c*W
    cont=low.union(hi)
    K4=reg+R*s/(s+4)-arb(4)*cont/3
    start=1+k*(a-C*K4)
    q_over_M2=12/t+arb(1469)*k/(240*arb.pi()**2*t)
    if source=='0':
        assert q_over_M2>0 and q_over_M2<arb(1.1)
    upper=7/s if label=='nominal' else arb(10)
    assert start>0 and start/4<upper
    # Choose an interior coefficient with a large margin to the previous scalar instability boundary.
    pivot=arb(1)
    assert start-4*pivot<0 and pivot<upper
    norm=16*arb.pi()**2*k
    j_lower=W/(960*arb.pi()**2);j_upper=2025*j_lower
    assert j_lower>0
    # At zeta=1 choose the independent Weyl parameter b=-A, i.e. T(0)=-A.
    A=start-4
    delta=arb('2e-122') if label=='nominal' else arb('5e-7')
    assert A<0 and -A*delta>norm*j_upper
    # T(-1)<0, T(-1+delta)>0; uniqueness and negative residue follow from the integral theorem.
    return dict(uniform_nonlocal_inverse_bound=(norm*j_upper).str(18),
                positive_J_lower=j_lower.str(20),uniform_J_upper=j_upper.str(20),
                matched_mass_squared_over_H2_above_one_minus=str(delta.str(15)),
                matched_mass_squared_over_H2_strictly_below_one=True,state=label,source=source,delta=d.str(16),kappa=k.str(18),static_wick_over_M2_at_zero_source=q_over_M2.str(16) if source=='0' else None,
                ward_at_zero_contact=start.str(28),zeta_endpoint_changes_sign=(start/4).str(21),
                endpoint_at_zeta_one=(start-4).str(21),previous_scalar_bound=upper.str(17),
                certified_negative_at_and_above_zeta_one=True,arb_precision_bits=ctx.prec)
def run():
    p=Path(__file__).resolve().parents[1]
    prior=json.loads((p/'results/massive-pole.json').read_text())['late_scale_comparison']
    return dict(bounds=[test((prior['required_mass_eV'],prior['M_reduced_eV']),'0','nominal'),
                        test(('.01','1'),'0','one percent Planck mass')],
                scope='Arb balls for the full scalar susceptibility at L=4. The identification with the tensor endpoint uses the separately derived exceptional Ward identity.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args()
    data=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(data)
    else:print(data,end='')
