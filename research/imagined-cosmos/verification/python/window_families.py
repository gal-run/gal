"""Continue inverse-fitted positive resonances to high order and check the even endpoint by an IVP."""
from math import pi,log
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
from scipy.special import eval_chebyu
from micro_thermal import read,save
from micro_neutrino import masses,osc
from micro_inverse import sectors
from micro_moment import images


def endpoint(n,g,q):
    def force(t,state):
        sn=np.sin(t);cs=np.cos(t);y=eval_chebyu(n-1,cs)/n
        yp=(np.cos(n*t)-cs*y)/sn
        z,zp,k,kp=state
        return [zp,-n*n*z-g*sn*y*y/2,kp,-n*n*k-g*y*z-q*sn*y**3/6+sn*y*yp**2]
    e=2e-7
    sol=solve_ivp(force,(e,pi-e),[0]*4,method="DOP853",rtol=1e-11,atol=1e-13,max_step=.022)
    assert sol.success
    return sol.y[2,-1]+e*sol.y[3,-1]


def main():
    data=read("results","micro-spin");ref=data["reference_eV4"];rows=[]
    for o,cases in data["orderings"].items():
        for case in cases:
            g=np.array(case["spin"])
            for number,fit in enumerate(case["fitted"]):
                start=np.log([fit["m0_eV"],fit["h_eV"]]);path=[]
                for n in [6,8,16,64,1024,None]:
                    x=0 if n is None else 1/n**2
                    def eq(v):
                        m,h=np.exp(v);ms=masses(o,osc["solar"]["d21"],abs(osc[o]["d32"]),m)
                        c,d,dd=sectors(ms,g,h)
                        return [c+d/2+ref/h**4,d-x*(3*d+dd)]
                    sol=root(eq,start,tol=1e-12)
                    assert max(abs(np.array(eq(sol.x))))<2e-11,(o,case["sector"],number,n)
                    start=sol.x;m,h=np.exp(start);ms=masses(o,osc["solar"]["d21"],abs(osc[o]["d32"]),m)
                    b,l,s,j,k=sum(z*images(mass/h) for mass,z in zip(ms,g))
                    u=j/(2*l+s);v=k/(2*l+s)
                    H=log(3)/2 if n is None else sum(1/(n+2*i+1) for i in range(n))
                    P=H/8*(12+u-(36+7*u)*x)**2+(1-x)/3-(100+14*u+v-(388+98*u+7*v)*x)/12
                    assert P>0
                    row=dict(n=n,m0_eV=m,h_eV=h,normalized_projection=P)
                    if n in (6,8):
                        cd=(12*(n*n-3)+(n*n-7)*u)/np.sqrt(2)
                        fourth=(100*n*n-388+(n*n-7)*(14*u+v))/2
                        shot=endpoint(n,cd,fourth);analytic=-pi*P/(2*n)
                        assert abs(shot-analytic)<2e-8,(shot,analytic)
                        row.update(iii=shot,analytic=analytic,absolute_error=abs(shot-analytic))
                    path.append(row)
                rows.append(dict(order=o,sector=case["sector"],branch=number,sequence=path))
    assert len(rows)==10
    save("window-families",dict(inverse_fitted=rows,reference_eV4=ref,number_of_endpoint_checks=20,
         interpretation="Each mass is chosen to illustrate a resonance at fixed external density. The Kaluza-Klein radius and absolute mass are inverse fits and cannot predict the supplied acceleration."))
    print("FAMILIES",len(rows),min(z["normalized_projection"] for r in rows for z in r["sequence"]),
          max(z.get("absolute_error",0) for r in rows for z in r["sequence"]),flush=True)


if __name__=="__main__":main()
