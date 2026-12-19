#!/usr/bin/env python3
"""Check which normalized response of a quadratic plus quintic group-field projection fixes its coupling."""
import argparse
from fractions import Fraction as F
import json
from math import factorial
from pathlib import Path


MU_S, MU_B = F(-2), F(-1)


def action(s, b, g, h, u=F(0), v=F(0)):
    return (MU_S*s*s/2 + MU_B*b*b/2 + s*(g*b**4+u*b**6) + h*b**5 + v*b**6)


def derivative_from_samples(evaluate, degree, derivative):
    """Extract a derivative at zero by polynomial interpolation on integer nodes."""
    total = F(0)
    for j in range(degree+1):
        polynomial = [F(1)]
        for k in range(degree+1):
            if k == j:
                continue
            factor = F(1,j-k)
            next_polynomial = [F(0)]*(len(polynomial)+1)
            for i,value in enumerate(polynomial):
                next_polynomial[i] -= k*value*factor
                next_polynomial[i+1] += value*factor
            polynomial = next_polynomial
        total += evaluate(j)*polynomial[derivative]*factorial(derivative)
    return total


def measure(s,b,g,h,u=F(0),v=F(0)):
    def field(y,z):
        return action(y,z,g,h,u,v)
    def spatial_score(k):
        return (field(s+1,b+k)-field(s-1,b+k))/2
    def timelike_derivative(order):
        return derivative_from_samples(lambda k:field(s,b+k),6,order)
    grad = (spatial_score(0),timelike_derivative(1))
    assert grad==(0,0)
    mixed = [derivative_from_samples(spatial_score,6,n) for n in (1,2,3)]
    hessian = [field(s+1,b)-2*field(s,b)+field(s-1,b),mixed[0],timelike_derivative(2)]
    return hessian,mixed[1],mixed[2]


def recover_quintic(B,T):
    b=3*B/T
    g=T**3/(108*B**2)
    s= -B*b/(4*MU_S)
    h= -(MU_B*b+B*s)/(5*b**4)
    return s,b,g,h


def controls():
    quintic=[]
    for scale in (F(1,2),F(1),F(2),F(3)):
        couplings=scale**3
        s,b=1/scale,2/scale
        g,h=couplings/8,-couplings/40
        H,T,U=measure(s,b,g,h)
        assert H==[MU_S,4,1]
        assert recover_quintic(H[1],T)==(s,b,g,h)
        identity=H[1]*U/T**2
        assert identity==F(2,3) and T==6*scale
        quintic.append({'common_coupling_multiplier':couplings,'fields':[s,b],
                        'couplings':[g,h],'hessian_ss_sb_bb':H,'T':T,'U':U,
                        'B_U_over_T_squared':identity})
    extensions=[]
    B,T,D=map(F,(4,6,1))
    for b in map(F,(1,2,3)):
        g=(5*B-b*T)/(8*b**3)
        u=(b*T-3*B)/(12*b**5)
        s= -(g*b**4+u*b**6)/MU_S
        force= -MU_B*b-s*B
        slope= D-MU_B-s*T
        h=(5*force-b*slope)/(5*b**4)
        v=(b*slope-4*force)/(6*b**5)
        H, observed_T, U=measure(s,b,g,h,u,v)
        assert H==[MU_S,B,D] and observed_T==T
        assert b*b*U-7*b*T+15*B==0
        extensions.append({'fields':[s,b],'couplings_g_h_u_v':[g,h,u,v],
                           'hessian_ss_sb_bb':H,'T':observed_T,'U':U,'B_U_over_T_squared':B*U/T**2})
    return quintic,extensions


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    quintic,extensions=controls()
    result={'convention':'Exact rationals. Regulated volume factor absorbed into couplings; fixed linear field coordinates.',
            'mass_parameters':[MU_S,MU_B],'quadratic_quintic_controls':quintic,
            'higher_operator_controls':extensions,
            'gap_in_quintic_couplings_at_identical_gaussian_kernel':quintic[-1]['couplings'][0]/quintic[0]['couplings'][0],
            'gap_in_mixed_couplings_at_identical_hessian_and_T':extensions[0]['couplings_g_h_u_v'][0]/extensions[-1]['couplings_g_h_u_v'][0]}
    args.output.write_text(json.dumps(result,default=str,sort_keys=True,indent=2)+'\n')
    print('Quintic span',result['gap_in_quintic_couplings_at_identical_gaussian_kernel'],
          'extended span',result['gap_in_mixed_couplings_at_identical_hessian_and_T'])
    print('Four-leg check',[str(c['B_U_over_T_squared']) for c in extensions])


if __name__=='__main__':
    main()
