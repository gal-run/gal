"""Check the consequence of free initial conditions for the public BK18 r template."""
from hashlib import sha256
import gzip
from pathlib import Path
import json
import numpy as np
from scipy.integrate import cumulative_trapezoid
from tensor_inverse import volume_solver

DATA = Path(__file__).resolve().parents[1]/"inputs"/"BK18_r_likelihood_20210607.txt.gz"
assert sha256(gzip.decompress(DATA.read_bytes())).hexdigest() == "b3320d2d5b739cbf04d23c2dc2f5275e706b861cc3a5eafa7e626121d0657889"
r, likelihood = np.loadtxt(DATA).T
assert 95 <= len(r) <= 105 and r[0] == 0 and np.all(np.diff(r)>0) and np.all(likelihood>=0)
cdf = cumulative_trapezoid(likelihood,r,initial=0)
upper = np.interp(.95*cdf[-1],cdf,r)
assert .034 < upper < .038
# At each k a common primordial tensor template can be pulled back through any
# nonsingular transfer. The dimensionless k here illustrates that algebra.
# Each released r is an amplitude of the same fixed downstream BK template.
cov = np.array([[1., .12],[.12, .91]])
cases = []
for k in (1.,3.):
    for e in (0.,.02,.04):
        transfer = volume_solver(k,e,0)(2)
        inverse = np.linalg.inv(transfer)
        source = inverse @ cov @ inverse.T
        assert np.linalg.eigvalsh(source)[0]>0
        returned = np.array([(transfer @ (amp*source) @ transfer.T)[0,0] for amp in r])
        scores = np.interp(returned,r,likelihood)
        error = float(np.max(np.abs(scores-likelihood)))
        assert error<1e-9
        cases.append(dict(k=k,e2=e,largest_r_error=float(np.max(np.abs(returned-r))),largest_likelihood_error=error))
print(json.dumps(dict(table_sha256=sha256(gzip.decompress(DATA.read_bytes())).hexdigest(),rows=len(r),
    r_range=[r[0],r[-1]],uniform_prior_trapezoidal_95=upper,at_r_zero=likelihood[0],
    source="https://lambda.gsfc.nasa.gov/data/suborbital/BICEPK_2021/BK18_r_likelihood_20210607.txt",
    hypothesis="Published downstream r template held common; arbitrary source-state functions of k.",
    shared_likelihood_checks=cases),indent=2,allow_nan=False))
