"""Find the double root directly, audit the width-zero asymptote and convert curvature into a conditional measurement."""
import json
import numpy as np
import mpmath as mp
from scipy.optimize import minimize_scalar,brentq
from collapse_background import V,write,S
from collapse_return import local
from collapse_harmonics import background

def mpspeed(x,g,e):
    p=2*e/x**3;j=2*p;M=mp.mpf('.3')
    shift=(j+2*e-6*e*g/x**2)/(1+e/p);h=mp.sqrt(1+shift)
    t=shift/(j*(1+h));v=2*M-4*e*t*t
    def scalar(xx):
        jj=4*e/xx**3;hh=mp.sqrt(1+(jj+2*e-6*e*g/xx**2)/(1+2*e/jj))
        return (1-(6*e*g/xx**2)/(jj+2*e))/(1+hh)
    td=x*h*mp.diff(scalar,x)
    return e*(24*p*t*t+4*h*t-4*td-v)/(3*v*(p+e))
def main():
    mp.mp.dps=60;r=json.loads((V/'results/collapse-return.json').read_text());out={}
    x0=4**(1/3);g0=(1-S)/x0
    for nm,w in r['witnesses'].items():
        e=w['eps'];E=mp.mpf(str(e))
        x,g=mp.findroot(lambda X,G:(mpspeed(X,G,E),mp.diff(lambda u:mpspeed(u,G,E),X)),(x0,g0))
        # An independent scan identifies all resolved local minima. Boundary zero at a=0 is excluded.
        def interior_min(g):
            grid=np.geomspace(.008,150,2500);y=local(grid,g,e)[3]
            ix=np.flatnonzero((y[1:-1]<y[:-2])&(y[1:-1]<=y[2:]))+1
            lows=[minimize_scalar(lambda xx:local(xx,g,e)[3],bounds=(grid[j-1],grid[j+1]),method='bounded').fun for j in ix]
            return min(lows)
        g2=brentq(interior_min,float(g)-.025,float(g)+.025);assert abs(g2-float(g))<1e-10
        K=6*e*w['a_touch_unit']**2*float(g);h=background(1,e,w['mu'],K)[2];ok=-K/h**2
        aa=w['a_touch_unit']*float(x);assert abs(K*w['a_touch_unit']/(1.5*w['mu']*g2)-1)<1e-9
        out[nm]=dict(gamma=float(g),x=float(x),grid_gamma=g2,a_at_first_zero=aa,OmegaK_if_critical=ok,sigma3_if_measured_zero=-ok/3,sigma5_if_measured_zero=-ok/5,
            zero_residual=float(abs(mpspeed(x,g,E))),density_curvature_product=K*w['a_touch_unit'],cold_gamma_limit=g0,cold_x_limit=x0)
        print('ONSET',nm,out[nm],flush=True)
    write('onset',out)
if __name__=='__main__':main()
