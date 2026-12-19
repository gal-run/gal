"""Re-evaluate Chandrasekaran v1 §§4.4, 5.3 at the level of its displayed formulae."""
import json
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
def evaluate():
    mp.mp.dps = 55
    rows = []
    for scale in [.75, 2., 7., 20., 100.]:
        # Absolute tail after N terms is at most 1/(2 s^2 N).
        # Summation by parts also gives 1/(2 s^2 (N+1)^2 |sin(1/s)|).
        n = 200_000
        modes = np.arange(1., n+1)
        direct = np.sum(np.exp(-2j*modes/scale)/modes**2) / (2*scale**2)
        closed = mp.polylog(2, mp.exp(-2j/mp.mpf(scale)))/(2*mp.mpf(scale)**2)
        bound = 1/(2*scale**2*(n+1)**2*abs(np.sin(1/scale)))
        error = float(abs(direct-complex(closed)))
        assert error < bound + 2e-15
        rows.append(dict(scale=scale,modes=n,real=float(closed.real),imag=float(closed.imag),
                         direct_error=error,summation_by_parts_bound=bound))
    q=Fraction(257,302)
    coeff=q/(2*(1-q))-Fraction(1,2)
    assert coeff==Fraction(106,45) and 2*coeff==Fraction(212,45)
    out=dict(reference='https://arxiv.org/html/2611.34924v1#S4.SS4',
             scope='Numerical and rational checks of two displayed formulas of a preprint. The construction of the gravitational Hilbert space, the clock, and the heat-kernel determinant are inputs to these checks.',
             coefficient_log_area=str(coeff),coefficient_log_length=str(2*coeff),
             ensemble='large Schwarzschild, fixed mass, angular momenta summed',rows=rows)
    (ROOT/'results/constrained-null-check.json').write_text(json.dumps(out,indent=2)+'\n')
    print('PAIR',json.dumps(rows),'COEFFICIENT',str(coeff))
if __name__=='__main__':evaluate()
