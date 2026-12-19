"""Two exactly soluble FLRW patches. Units c = H_at_emission = 1."""
import json
from math import exp, log1p, sqrt
from scipy.integrate import quad
from scipy.optimize import brentq
import sympy as s

eta=s.symbols("eta", real=True)
results={}
for name,a,cosmic_a in (("radiation",1+eta,lambda t:sqrt(1+2*t)),
                        ("vacuum",1/(1-eta),exp)):
    hubble=s.diff(a,eta)/a**2
    acceleration=s.diff(hubble,eta)/a+hubble**2
    sign=float(acceleration.subs(eta,0))
    assert hubble.subs(eta,0)==1
    assert sign==(-1 if name=="radiation" else 1)
    rows=[]
    for d in [.001,.01,.05,.15]:
        # Null curves obey d(chi)/d(eta) = +-1 on the common patch.
        if name=="radiation": proper=2*d+2*d*d
        else: proper=-log1p(-2*d)
        def ray(start,end):
            return quad(lambda t:1/cosmic_a(t),start,end,epsabs=1e-14)[0]
        reflection=brentq(lambda t:ray(0,t)-d,0,2*d+1,xtol=1e-15)
        reception=brentq(lambda t:ray(reflection,t)-d,reflection,3*d+1,xtol=1e-15)
        assert abs(reception-proper)<1e-13
        rows.append([d,proper,reception])
    results[name]=dict(initial_H=1,acceleration=sign,echoes=rows)
d=s.symbols("d")
difference=-s.log(1-2*d)-(2*d+2*d*d)
coefficient=difference.diff(d,3).subs(d,0)/6
assert coefficient==s.Rational(8,3)
results["echo_difference_cubic"]=str(coefficient)
print(json.dumps(results,indent=2))
