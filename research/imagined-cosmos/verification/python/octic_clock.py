"""A finite redshift rate experiment conditional on the homogeneous Octic span."""
from fractions import Fraction as Q
import json
from math import sqrt
from random import Random

import sympy as sp
from matter_clock import CONFIG, MODEL

s=Q(MODEL["s"])
h=((1+s)**3-1)/5
u=[1+i*h for i in range(6)]
standard=[Q(v,60) for v in (-137,300,-300,200,-75,12)]
T=sp.Matrix([[i**j for i in range(6)] for j in range(6)])
exact=T.inv()*sp.Matrix([0,1,0,0,0,0])
assert [Q(str(v)) for v in exact]==standard
rng=Random(2601128)
for _ in range(60):
    coefficients=[Q(rng.randint(-100,100),rng.randint(1,30)) for _ in range(6)]
    polynomial=lambda v:sum(a*v**i for i,a in enumerate(coefficients))
    assert sum(w*polynomial(i*h) for i,w in enumerate(standard))/h==coefficients[1]
weights=[Q(3,2)*w*ui/h for w,ui in zip(standard,u)]
sigma=.65/(3*sqrt(sum(float(a)**2 for a in weights[1:])))
# The exact same derivatives exclude the narrow transient from the homogeneous span:
# multiplying its denominator and setting z=-d gives a nonzero rational obstruction.
obstructions=[-Q(13,10)*d*d*(1-d)**3 for d in map(Q,("0.1","0.03","0.01","0.003","0.001","0.0003"))]
assert all(v<0 for v in obstructions)
print(json.dumps(dict(redshifts=[float(v)**(1/3)-1 for v in u],weights=[float(w) for w in weights],
  absolute_standard_error_in_H2_over_H02=sigma,noise_weight_norm=sqrt(sum(float(a)**2 for a in weights[1:])),
  polynomial_replays=60,pole_residuals_exact=list(map(str,obstructions)),
  conditions="Exact H0, independent equal absolute squared-rate uncertainties at five nonzero nodes, flat homogeneous Octic plus optional conserved dust."),indent=2))
