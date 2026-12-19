"""Resonances accumulating at the Minkowski endpoint and the first nonlinear obstructions."""
from math import pi
import numpy as np
from scipy.integrate import solve_ivp,quad
from scipy.optimize import brentq
from scipy.special import eval_chebyu
from solar_counts import load_json,write_result
from solar_cone import Fjet,branch
from solar_spectrum import local_jet,one


def stationary_jets(h):
    f=[Fjet(h,k) for k in range(5)]
    mu=2+f[2]/f[1]
    g=(8*f[1]+6*f[2]+f[3])/(np.sqrt(2)*f[1])
    h4=(24*f[1]+24*f[2]+8*f[3]+f[4])/(2*f[1])
    omega=np.sqrt(mu+1)
    slope=(f[3]*f[1]-f[2]**2)/(2*omega*f[1]**2*(-f[1]-f[2]/2))
    return g,h4,slope


def even_mode(n,g,h4):
    denom=np.array([n*n-(2*j+1)**2 for j in range(n)])
    comb=g*g/(2*n)*np.sum(1/denom)+(n*n-1)/3-h4/6
    projection=(-1)**(n+1)*pi*comb/(2*n**3)
    coeff=-g/(2*n*n*denom)
    homogeneous=-sum(c*(2*j+1) for j,c in enumerate(coeff))
    def functions(t):
        x=np.cos(t);s=np.sin(t);y=eval_chebyu(n-1,x)/n
        yp=(np.cos(n*t)-np.cos(t)*y)/s
        second=sum(c*eval_chebyu(2*j,x) for j,c in enumerate(coeff))+homogeneous*y
        return y,yp,second
    def integrand(t):
        y,yp,second=functions(t)
        return np.sin(t)**2*(-g*y*y*second-h4*y**4/6+y*y*yp*yp)
    integral=(-1)**(n+1)*quad(integrand,0,pi,epsabs=1e-11)[0]
    def source(t):
        y,yp,second=functions(t)
        return np.sin(t)*(-g*y*second-h4*y**3/6+y*yp**2)
    # Independent initial-value integration of the third-order field and second-order metric.
    def ode(t,data):
        z,zp,b,bp=data;y,yp,second=functions(t)
        return [zp,-n*n*z+source(t),bp,-b+np.sin(t)*((n*n-1)*y*y-yp*yp)/2]
    delta=1e-7
    sol=solve_ivp(ode,(delta,pi-delta),[0]*4,rtol=1e-11,atol=1e-13,method="DOP853",max_step=.025,dense_output=True)
    def wm(t):
        y=functions(t)[0]
        return np.sin(t)*(1-y*y)/4
    assert max(abs(sol.sol(t)[2]-wm(t)) for t in np.linspace(.01,pi-.01,69))<2e-10
    z=sol.y[0,-1]+delta*sol.y[1,-1]
    assert abs(z-projection)<2e-9 and abs(integral-projection)<1e-10
    return dict(order=3,mode=n,field_projection=projection,scalar_metric_integral=integral,third_order_initial_value=z,
                metric_endpoint=float(sol.y[2,-1]+delta*sol.y[3,-1]),cubic=g,quartic=h4,combination=comb)


def odd_mode(n,g):
    residue=-pi*g/(4*n**3)
    def ode(t,q):
        y=eval_chebyu(n-1,np.cos(t))/n
        return [q[1],-n*n*q[0]-g*np.sin(t)*y*y/2]
    sol=solve_ivp(ode,(0,pi),[0,0],rtol=2e-12,atol=2e-14,method="DOP853",max_step=.025)
    assert abs(sol.y[0,-1]-residue)<2e-11
    return dict(order=2,mode=n,field_projection=residue,second_order_initial_value=sol.y[0,-1],cubic=g)


def main():
    c=brentq(lambda h:Fjet(h,1),1.5,1.94,xtol=2e-15);rho0=-Fjet(c,0)
    B,C=Fjet(c,2),Fjet(c,3)
    cases=[];nonlinear=[]
    for n in [4,5,6,8,12,20,40,80,160,512,1024]:
        eps=1/(n*n-3)
        eq=lambda h:Fjet(h,1)-eps*Fjet(h,2)
        h=brentq(eq,c,2.3,xtol=1e-15);rho=branch(h)["rho_MeV4"]
        l=np.log(h/c)
        # l=eps+ C eps^2/(2B); rho_c-rho=B eps/2+(B+C)eps^2/2.
        first=B*eps/2;nextterm=(B+C)*eps**2/2
        row=dict(n=n,h_MeV=h,rho_MeV4=rho,eps=eps,log_distance=l,density_gap=rho0-rho,
                 leading=first,through_second=first+nextterm,ratio_log=l/eps)
        if n>=80:assert abs(row["density_gap"]/(first+nextterm)-1)<3e-5
        if n in (4,5,6,8):
            g,q,slope=stationary_jets(h)
            check=even_mode(n,g,q) if n%2==0 else odd_mode(n,g)
            node_slope=pi*(-1)**n*slope/n
            check.update(rho_MeV4=rho,h_MeV=h,source_retuning_coefficient=-check["field_projection"]/node_slope,
                         retuning_amplitude_power=check["order"]-1)
            nonlinear.append(check)
        cases.append(row)
    alternate={}
    for bosons,br in [(4,(.74,.85)),(5,(.48,.55))]:
        def f(d):
            r=one(d*d,bosons,0)
            return r["omega"]-5 if r else 100.
        d=brentq(f,*br)
        r=one(d*d,bosons,0);assert abs(r["omega"]-5)<1e-8
        alternate[str(bosons)]=dict(Dirac_keV=d,h_MeV=r["h_MeV"],omega=r["omega"])
    report=dict(endpoint_MeV=c,rho_c_MeV4=rho0,B=B,C=C,cases=cases,nonlinear=nonlinear,
                different_mass_zero_density=alternate,scope="Infinitely many linear regular modes near the simple endpoint. For fixed n and prescribed vacuum density the reported finite-amplitude Taylor coefficients test higher-order solvability, not all possible isolated nonlinear solutions.")
    write_result("solar-tower",report)
    print("TOWER",c,rho0,B,C,[(r["mode"],r["field_projection"],r["source_retuning_coefficient"]) for r in nonlinear],alternate,flush=True)


if __name__=="__main__":main()
