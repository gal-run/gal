"""Differentiate the local quadratic metric action and the exceptional diffeomorphism."""
import argparse
import json
from pathlib import Path
import sympy as S

def run():
    t=S.symbols('t',real=True);H=S.symbols('H',positive=True);h=S.Function('h')(t);q=S.symbols('q')
    e=[S.Rational(1),S.Rational(-1,3),S.Rational(-2,3)];norm=sum(v*v for v in e)
    rates=[H+q*ei*S.diff(h,t)/2 for ei in e]
    R=S.expand(2*sum(S.diff(z,t) for z in rates)+sum(z*z for z in rates)+sum(rates)**2)
    assert S.simplify((R-12*H**2)/q**2-norm*S.diff(h,t)**2/4)==0
    A,M2,xi,Q=S.symbols('alpha M2 xi Q')
    lag=S.expand((M2-xi*Q)*R/2+A*R**2)
    F=S.simplify(8*lag.coeff(q,2)/(norm*S.diff(h,t)**2))
    assert S.expand(F-(M2-xi*Q+48*A*H**2))==0
    eta=S.symbols('eta',positive=False,nonzero=True)
    x,y,z=S.symbols('x y z');coord=(eta,x,y,z);X=S.Matrix([x,y,z])
    E=S.Matrix([[2,3,-1],[3,-1,4],[-1,4,-1]])
    shape=(X.T*E*X)[0];v=S.Matrix([shape/4,*list(eta*E*X/2)])
    metric=S.diag(-1,1,1,1)/(H*eta)**2;inv=metric.inv();sigma=shape/(4*eta)
    connection=[[[S.simplify(sum(inv[i,k]*(S.diff(metric[k,j],coord[l])+S.diff(metric[k,l],coord[j])-S.diff(metric[j,l],coord[k]))/2 for k in range(4))) for l in range(4)]for j in range(4)]for i in range(4)]
    lie=S.Matrix(4,4,lambda i,j:S.simplify(sum(v[k]*S.diff(metric[i,j],coord[k])+metric[k,j]*S.diff(v[k],coord[i])+metric[i,k]*S.diff(v[k],coord[j]) for k in range(4))))
    shear=S.zeros(4);shear[1:,1:]=eta*E/(H*eta)**2
    assert (lie+2*sigma*metric-shear).applyfunc(S.simplify)==S.zeros(4)
    cov=S.Matrix(4,4,lambda i,j:S.diff(sigma,coord[i],coord[j])-sum(connection[k][i][j]*S.diff(sigma,coord[k]) for k in range(4)))
    lap=S.simplify(sum(inv[i,j]*cov[i,j] for i in range(4) for j in range(4)))
    assert S.simplify(lap+4*H**2*sigma)==0
    P=(cov-metric*(lap+3*H**2*sigma)).applyfunc(S.simplify)
    assert (P-H**2*shear/2).applyfunc(S.simplify)==S.zeros(4)
    # General radial Weyl/shear actions in conformal time, smooth homogeneous mode.
    vexp=S.symbols('p');b=S.symbols('b',positive=True)
    G=b**(-vexp);a=1/(H*b);L=vexp*(vexp+3)
    assert S.simplify(S.diff(a**2*S.diff(G,b),b)/(a**4*H**2*G)-L)==0
    assert S.simplify(S.diff(G,b,4)/(a**4*H**4*G)-L*(L+2))==0
    return dict(exact_Bianchi_R=str(R),tensor_einstein_coefficient=str(F),trace_shift_per_alpha=-12,
                metric_diffeomorphism_component_tests=16,exceptional_hessian_component_tests=16,
                exceptional_scalar_laplacian_over_H2=-4,exceptional_tensor_L=-2,
                einstein_operator='L',weyl_operator='L(L+2)',
                normalized_local_inverse='(M2-xi*Q+4*alpha*R)/M2 - 4*gamma*H2/M2*(L+2)',
                direct_time_operator_checks=2,curvature_shear_factor='p*(p+1) in the electric Weyl tensor')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',nargs='?');a=p.parse_args()
    data=json.dumps(run(),indent=2)+'\n'
    if a.path:Path(a.path).write_text(data)
    else:print(data,end='')
