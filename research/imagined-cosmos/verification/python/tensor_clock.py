"""Proper matter-clock interval and unit-speed conformal wavefront, in model units."""
from pathlib import Path
import json
import numpy as np
from scipy.integrate import quad, solve_ivp
from tensor_inverse import cfg, rate

X1, X2 = 1.2, 2.
def integrate(case):
    e, j = case["e2"], case["e3"]
    proper = quad(lambda x:1/(3*x*np.sqrt(rate(x,e,j))),X1,X2,epsabs=1e-13)[0]
    front = quad(lambda x:1/(3*x**(4/3)*np.sqrt(rate(x,e,j))),X1,X2,epsabs=1e-13)[0]
    # Independent equations in scalar time, with two event surfaces at fixed physical volume.
    w = np.sqrt(1.5)
    def rhs(chi,y):
        r, dr, t, eta = y
        force = w*w/r**3+1.5*r+4.5*(1-5*e/3-4*j)*r**5
        force -= 6*(.1-2.5*e-4.5*j)*r**7+7.5*e*r**9+9*j*r**11
        return [dr,force,r*r/w,r**(4/3)/w]
    def first(chi,y): return y[0]**2-X1
    def last(chi,y): return y[0]**2-X2
    last.terminal = True
    second = solve_ivp(rhs,(0,2),[1,0,0,0],events=[first,last],method="DOP853",
                       max_step=.01,rtol=1e-13,atol=1e-14)
    assert second.success and all(len(events)==1 for events in second.y_events)
    time,distance = (second.y_events[1][0]-second.y_events[0][0])[2:]
    assert max(abs(proper-time),abs(front-distance))<1e-11
    return dict(label=case["label"],proper_interval=proper,conformal_radius=front,
                independent_proper=time,independent_radius=distance)
rows = [integrate(case) for case in cfg["backgrounds"]]
assert rows[0]["proper_interval"]<rows[1]["proper_interval"]<rows[2]["proper_interval"]
assert rows[0]["conformal_radius"]<rows[1]["conformal_radius"]<rows[2]["conformal_radius"]
diff=rows[2]["proper_interval"]-rows[0]["proper_interval"]
print(json.dumps(dict(volume_endpoints=[X1,X2],backgrounds=rows,ideal_proper_time_sigma=diff/3,
    fractional_sigma_relative_to_reference=diff/(3*rows[0]["proper_interval"])),indent=2))
