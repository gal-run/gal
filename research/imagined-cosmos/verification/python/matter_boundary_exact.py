"""Exact monomial checks and a high-precision Volterra inversion control."""
from fractions import Fraction as Q
from math import factorial
import json
from pathlib import Path
import sys

import mpmath as mp


def beta_moment(power, cone_power):
    """Integral from zero to one of x^power (1-x)^cone_power."""
    return Q(factorial(power)*factorial(cone_power),factorial(power+cone_power+1))


def limits():
    # a ∝ t^p, F=a^2 A∝t^j, G=a A∝t^(j-p); units k=1 and a(T)=1.
    rows=[]
    for era,p,j in (("radiation",1,6),("pressureless_matter",2,10)):
        original=2*(Q(2,3)*beta_moment(j,3) + beta_moment(j+1,2))
        denom=beta_moment(j-p,3)
        local=2*(1+Q(j,3))
        assert original==local*beta_moment(j,3)
        rows.append({"era":era,"scale_factor_power":p,"F_power":j,
                     "local_response_per_Ka":str(local),
                     "required_cone_average_per_Ka":str(original/denom),
                     "bulk_action_coefficient_per_Ka_if_regular":str(local/2)})
    assert rows[0]["required_cone_average_per_Ka"]=="18/5"
    assert rows[1]["required_cone_average_per_Ka"]=="30/7"
    return rows


def independent_analytic_check():
    mp.mp.dps=60
    third=mp.mpf(1)/3
    f=lambda u: u**4*mp.exp(u/3)
    g=lambda u: u**3*(1+u/7)
    fp=lambda u: u**3*mp.exp(u/3)*(4+u/3)
    k=mp.mpf("0.003")
    def geom(t):
        return 2*k*mp.quad(lambda u: ((2*third)*(t-u)**3+u*(t-u)**2)*f(u),[0,t])
    # A fourth derivative localizes the cubic kernel. We use a deliberately
    # different analytic f,g pair to check the inverse away from FLRW histories.
    rows=[]
    for t in map(mp.mpf,["0.2","0.75","1.4"]):
        true=2*k*(f(t)+t*fp(t)/3)/g(t)
        recovered=mp.diff(geom,t,4)/(6*g(t))
        reconstructed=mp.quad(lambda u:(t-u)**3*2*k*(f(u)+u*fp(u)/3),[0,t])
        inc=lambda x:mp.quad(lambda u:(x-u)**3*g(u)*(1+u/5+u**3),[0,x])
        injected=1+t/5+t**3
        inverse=mp.diff(inc,t,4)/(6*g(t))
        errors=[abs(recovered/true-1),abs(reconstructed/geom(t)-1),abs(inverse/injected-1)]
        assert max(errors)<mp.mpf("1e-45")
        rows.append({"time":str(t),"injected_source_response":float(injected),
                     "recovered_injection":float(inverse),"maximum_relative_error":float(max(errors))})
    return rows


def main(dest):
    # Every term can be tested before linear combinations or smooth limits.
    for j in range(33):
        old=2*(Q(2,3)*beta_moment(j,3)+beta_moment(j+1,2))
        assert old==2*(1+Q(j,3))*beta_moment(j,3)
    eras=limits()
    repaired=Q(eras[0]["local_response_per_Ka"])
    needed=Q(eras[1]["local_response_per_Ka"])
    result={"exact_monomial_degrees_checked":[0,32],"era_limits":eras,
            "radiation_matched_power_law_shortfall_in_matter_relative_to_required":str(1-repaired/needed),
            "matter_to_radiation_required_normalization":str(needed/repaired),
            "injected_source_and_fourth_derivative":independent_analytic_check(),
            "interpretation":"Response fixed for the leading homogeneous causal equation. Effective action density to achieve the leading scaling varies as a^-2 if local in a. Its integration constant contributes a term proportional to a^-4 that cancels from this variation. Neither scaling by itself establishes the stress tensor of a physical fluid."}
    dest.write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    main(Path(sys.argv[1]))
