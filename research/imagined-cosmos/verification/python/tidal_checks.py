"""Differentiate the optical equation and proper-time scale factor without using the Lean expressions."""
import json
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def run():
    a, v, w, j, s, x, y, g, m, k, b, c, q, t = sp.symbols("a v w j s x y g m k b c q t", real=True)
    def radial(expr):
        return sp.diff(expr, a)*v + sp.diff(expr, v)*w - sp.diff(expr, x)*x*x
    second = m/2+2*b*a**3-k*a+g*a*x*x
    third, fourth = radial(second), radial(radial(second))
    def difference(expr):
        return expr-expr.subs({b:c,x:y}, simultaneous=True)
    balanced = c-g*(x*x-y*y)/(2*a*a)
    speed = (x*x+x*y+y*y)/(x+y)
    qstar = -1+3*(x*y/(x*x+x*y+y*y))**2
    match = {b:balanced,v:-a*speed,w:a*speed**2*(1-q)}
    assert sp.factor(difference(second).subs(match, simultaneous=True))==0
    assert sp.factor(difference(third).subs(match, simultaneous=True))==0
    delta = sp.factor(difference(fourth).subs(match, simultaneous=True))
    assert sp.factor(delta+4*(balanced-c)*a**3*speed**2*(q-qstar))==0
    params={m:sp.Rational(43,9),k:0,g:1,a:1,v:-sp.Rational(7,6),w:sp.Rational(43,18)}
    toy=[]
    for coef, inverse in [(-sp.Rational(1,2),1),(-sp.Rational(1,8),sp.Rational(1,2))]:
        inp={**params,b:coef,x:inverse}
        toy.append([str(z.subs(inp)) for z in (second,third,fourth)])
    assert toy[0]==toy[1] and qstar.subs({x:1,y:sp.Rational(1,2)})== -sp.Rational(37,49)
    # Generate the radial derivative by applying -a*d/dproper_time four times.
    def photon(f):
        return -a*(sp.diff(f,a)*v+sp.diff(f,v)*w+sp.diff(f,w)*j+sp.diff(f,j)*s)
    clock=a
    for _ in range(4):
        clock=sp.expand(photon(clock))
    assert sp.diff(clock,s)==a**4
    assert sp.simplify(clock-(a*v**4+11*a**2*v**2*w+4*a**3*w**2+7*a**3*v*j+a**4*s))==0
    # Test equal acceleration and jerk, then vary only the matched deceleration.
    # Select the common dust that realizes the prescribed acceleration in each example.
    examples=[]
    for inv1,inv2 in [(1,2),(1,7),(sp.Rational(1,3),2),(sp.Rational(5,4),sp.Rational(1,2))]:
        q0=sp.factor(qstar.subs({x:inv1,y:inv2}))
        assert -1<q0<-sp.Rational(2,3)
        for dec in [-sp.Rational(6,5),-sp.Rational(2,3),-sp.Rational(11,20),0,q0]:
            p={x:inv1,y:inv2,c:sp.Rational(-1,8),a:1,g:1,k:0,q:dec}
            velocity=-speed.subs(p)
            coef=balanced.subs(p)
            accel=velocity**2*(1-dec)
            dust=2*(accel-2*coef-sp.Rational(inv1)**2)
            p.update({b:coef,v:velocity,w:accel,m:dust})
            assert sp.simplify(difference(second).subs(p))==0 and sp.simplify(difference(third).subs(p))==0
            gap=sp.factor(difference(fourth).subs(p)/velocity**4)
            predicted=sp.factor(-4*(p[b]-p[c])/velocity**2*(dec-q0))
            assert gap==predicted and (gap==0)==(dec==q0)
            examples.append(dict(inv1=str(inv1),inv2=str(inv2),q=str(dec),q_star=str(q0),dimensionless_snap_gap=str(gap)))
    # Prospective example. The tolerance is for a single Gaussian snap statistic,
    # with all common lower derivatives and both hypotheses already fixed.
    dec=-sp.Rational(11,20);shift_fraction=sp.Rational(1,100)
    separating=4*shift_fraction*(dec+sp.Rational(2,3))
    result=dict(positive_horizons="x,y>0; x!=y",qstar=str(qstar),fourth_radial_from_proper_time=str(clock),
                inner_control=dict(q="-37/49",profiles=toy),exact_controls=examples,
                forecast=dict(q=str(dec),delta_b_over_H2=str(shift_fraction),min_snap_separation=str(separating),
                              max_single_statistic_sigma_for_three_sigma=str(separating/3),
                              scope="Prospective sensitivity with conditional exact lower-derivative matching; q and the one-percent shift are illustrative design inputs. A survey test needs the joint nuisance covariance."))
    out=ROOT/"results/tidal-derivatives.json"
    out.write_text(json.dumps(result,indent=2)+"\n")
    print("CLOCK",clock,"TOY",toy,"GRID",len(examples),"FORECAST",result["forecast"])


if __name__=="__main__":
    run()
