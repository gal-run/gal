"""Symbolic cross-check with rational polynomial coefficients, independent of the Lean proof."""
from pathlib import Path
import json
import sympy as s

ROOT=Path(__file__).resolve().parents[1]
def run():
    y,A,U,d=s.symbols('y A U d',positive=True)
    a=s.Function('a')(y);q=y*a;D=lambda v:-y*s.diff(v,y)
    before=D(D(q))+3*D(q)+U*q**3-A*q-d*y**3/2
    residual=s.factor(before/y**3-(s.diff(a,y,2)+U*a**3-(A+2)*a/y**2-d/2))
    assert residual==0
    x,B,M,L,p,b=s.symbols('x B M L p q')
    poly=s.Poly((B+M*x+L*x**4)*(-p+2*b*x**3)**2-4*x*(p+b*x**3)**3,x)
    coefficients={i:s.factor(poly.nth(i)) for i in range(11) if poly.nth(i)!=0}
    assert set(coefficients)=={0,1,3,4,6,7,10}
    assert s.simplify(coefficients[4].subs({L:b,M:4*p})+27*b*p**2)==0
    assert s.simplify(poly.as_expr().subs({B:0,M:0,p:0,L:b}))==0
    v,t,C=s.symbols('v t C',positive=True)
    shape=v/s.sqrt(C-t*v**3)
    curvature=s.factor(s.diff(shape,v,2))
    expected=3*t*v**2*(8*C+t*v**3)/(4*(C-t*v**3)**s.Rational(5,2))
    assert s.simplify(curvature-expected)==0
    k=x**2*(1-x)**2;roots=s.solve(s.diff(k,x,2),x)
    assert s.integrate(k,(x,0,1))==s.Rational(1,30)
    assert all(s.simplify(abs(s.diff(k,x).subs(x,r))-1/(3*s.sqrt(3)))==0 for r in roots)
    data=dict(radial_to_optical_residual=str(residual),
       polynomial_coefficients={str(i):str(v) for i,v in coefficients.items()},
       quartic_after_substitution=str(s.factor(coefficients[4].subs({L:b,M:4*p}))),
       convex_minorant_second_derivative=str(expected),kernel_area='1/30',kernel_max_abs_derivative='1/(3 sqrt(3))',
       pure_de_sitter_polynomial_zero=True)
    (ROOT/'results/optical-algebra.json').write_text(json.dumps(data,indent=2)+'\n')
    print('SYMBOLIC',data)
if __name__=='__main__':run()
