"""Enumerate Standard Model centers, fixed-colour and correlated holonomy periods, and a neutral spin obstruction."""
from itertools import product
from fractions import Fraction
from math import gcd
from holonomy_circle import save


def center_for_turn(k):
    # Electron-normalized 2pi rotation lifted by exp(i theta T3), exp(i theta Y).
    # Components of z^k in Z3, Z2 and in units of 2pi/6 in hypercharge.
    return k % 3, k % 2, k % 6


def main():
    # The weight tuple is color triality, doublet parity, 6Y, in left/right particle conventions.
    reps = dict(Q=(1,1,1), u=(1,0,4), d=(1,0,-2), L=(0,1,-3), e=(0,0,-6), N=(0,0,0), H=(0,1,3))
    def phase(center, rep):
        k,l,m = center
        t,p,y = rep
        return (Fraction(k*t,3) + Fraction(l*p,2) + Fraction(m*y,6)) % 1
    centers = list(product(range(3), range(2), range(6)))
    trivial = {z for z in centers if all(phase(z, r)==0 for r in reps.values())}
    assert trivial == {center_for_turn(k) for k in range(6)}
    spin_candidates = [z for z in centers if all(phase(z, r)==(0 if label=="H" else Fraction(1,2)) for label,r in reps.items())]
    assert not spin_candidates
    rows = []
    for order in (1,2,3,6):
        step = 6//order
        subgroup = {center_for_turn(k) for k in range(0,6,step)}
        fixed = next(n for n in range(1,7) if (0,n%2,n%6) in subgroup)
        correlated = next(n for n in range(1,7) if center_for_turn(n) in subgroup)
        assert fixed == 3*step//gcd(3,step) and correlated==step
        rows.append(dict(quotient_order=order, fixed_color_period_in_electron_turns=fixed,
                         center_compensated_period_in_electron_turns=correlated, compensating_color_triality=correlated%3,
                         electron_minima_per_fixed_color_period=fixed))
    save("spin", dict(weight_convention="color triality, weak doublet parity, integer 6Y", representations=reps, quotient_classes=rows,
       common_phase_flip_count=len(spin_candidates), neutral_singlet_phase_for_every_center="1",
       boundary_condition="Product-framed periodic neutral spinor. A smooth spin disk induces bounding antiperiodic spin on its boundary. No central Standard Model gauge transformation can change the sign of a gauge-neutral fermion.",
       flux="On an open disk Stokes gives boundary angle equal to the integrated curvature modulo the appropriate period. Integral flux quantization compares closed surfaces with allowed charge/colour bundles. A nonzero boundary angle alone does not prohibit a smooth connection. Defects, extra gauge groups and non-disk decays are unclassified."))
    print("quotient orders, fixed and correlated periods",[(r["quotient_order"],r["fixed_color_period_in_electron_turns"],r["center_compensated_period_in_electron_turns"]) for r in rows])


if __name__ == "__main__":
    main()
