"""Certify the infinitely many resonances and bound all one-loop stationary parents with h <= 1 eV."""
from decimal import Decimal
from math import pi
import numpy as np
from flint import arb
from solar_interval import bounds, B0
from solar_cone import NEUTRALS, PARTICLES
from solar_counts import load_json, write_result


def main():
    a,b,r=map(Decimal,("1.79395","1.79419","1.79510"))
    left, right, far = [bounds(str(u),str(u)) for u in [a,b,r]]
    assert left[1]<0 and right[1]>0
    grid=[str(a+(r-a)*j/12) for j in range(13)]
    boxes=[bounds(x,y) for x,y in zip(grid,grid[1:])]
    assert all(z[2]>0 and z[1]+z[2]/2>0 for z in boxes)
    assert far[1]/far[2]>arb("0.0001")
    root_bounds=bounds(str(a),str(b))
    total=PARTICLES["neutral_bosons"]+2*len(NEUTRALS)+4+4+2+1
    cap=5*total*B0
    assert total==28 and cap<16
    # Independent consistency check: laboratory masses sorted by value coincide
    # with the actual compact symmetry-plane eigenvalues at this benchmark.
    phase=np.array(load_json("results","holonomy-circle")["cases"]["one_keV"]["spectrum_eV"])
    err=float(max(abs(np.sort(NEUTRALS)*1e6-phase)/phase))
    assert err<1e-13,err
    record=dict(endpoint_h_bracket_MeV=[str(a),str(b)],endpoint_density_MeV4=str(-root_bounds[0]),
                sign_left=str(left[1]),sign_right=str(right[1]),positive_second_all=all(z[2]>0 for z in boxes),
                ratio_at_right=str(far[1]/far[2]),right_h_MeV=str(r),all_integer_n_at_least=128,
                signed_density_strictly_decreasing=all(z[1]+z[2]/2>0 for z in boxes),
                parent_max_inverse_length_eV=1,parent_min_circumference_um=PARTICLES["hbarc_eV_um"],
                species_absolute_count=total,parent_density_cap_eV4=str(cap),conservative_cap_eV4=16,
                phase_spectrum_relative_difference=err,
                derivation="For F=h^4 C, |C|<=g*pi^2/90 by t^2K2(t)<=2. The log derivative of C is bounded by 4g*pi^2/90 since t^3K1(t)<=t^3K3(t)<=8. Stationarity gives |rho|=|F+F'/2|<=5g(pi^2/90)h^4. Compare with the independently certified +/-10^20 eV^4 nonresonance interval. The all-integer statement uses continuity, the nondegenerate zero, positive F'' and the endpoint ratio via intermediate values.")
    write_result("solar-domain",record)
    print("DOMAIN",record,flush=True)


if __name__=="__main__":main()
