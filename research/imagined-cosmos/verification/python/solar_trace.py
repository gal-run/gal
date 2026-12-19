"""Numerical spin traces, polarized Dirac controls and a detector-independent signal ceiling."""
import json
import numpy as np
from scipy.special import ndtr
from solar_counts import DATA,MASS,SOURCE,WINDOW,calculate,eweights,pair_grid,published_window,quadrature,spectral_terms,write_result


def matrices():
    identity=np.eye(2);zero=np.zeros((2,2));eye=np.eye(4)
    g=[np.diag([1.,1.,-1.,-1.])]
    for s in ([[0,1],[1,0]],[[0,-1j],[1j,0]],[[1,0],[0,-1]]):
        a=np.array(s);g.append(np.block([[zero,a],[-a,zero]]))
    g5=1j*g[0]@g[1]@g[2]@g[3]
    return np.array(g),(eye-g5)/2,(eye+g5)/2,g5


G,L,R,G5=matrices()
METRIC=np.array([1,-1,-1,-1])
EYE=np.eye(4)


def slash(p):
    return np.einsum("i,ijk->jk",p*METRIC,G)


def scalar(v,w):
    return v@(w*METRIC)


def trace(s,r,gl,gr,y,polar):
    # Work in the electron-pair rest frame. The light neutrino points along +z.
    z=np.sqrt(s);p=(1-s)/(2*z);e=z/2;k=np.sqrt(s/4-r)
    parent=np.array([p+z,0,0,p]);nu=np.array([p,0,0,p])
    spin=np.array([p,0,0,p+z])*(-polar)
    minus=np.array([e,k*np.sqrt(1-y*y),0,k*y]);plus=2*np.array([e,0,0,0])-minus
    H=(slash(parent)+EYE)@(EYE+G5@slash(spin))/2
    left=np.array([g@L for g in G]);current=[sg*g@(gl*L+gr*R) for sg,g in zip(METRIC,G)]
    def bar(x):return G[0]@x.conj().T@G[0]
    neutrino=slash(nu);electron=slash(minus)+np.sqrt(r)*EYE;positron=slash(plus)-np.sqrt(r)*EYE
    value=8*sum(np.trace(neutrino@left[i]@H@bar(left[j]))*
                np.trace(electron@current[i]@positron@bar(current[j])) for i in range(4) for j in range(4))
    hyp=parent-spin
    exact=64*(gl**2*scalar(hyp,plus)*scalar(nu,minus)+gr**2*scalar(hyp,minus)*scalar(nu,plus)+gl*gr*r*scalar(hyp,nu))
    return value.real,exact


def polarization_terms(s,r,weights):
    b=np.sqrt(1-4*r/s)
    gr=DATA["sin2_thetaW"];gl=np.array([.5+gr,-.5+gr,-.5+gr])
    return (1-s)**2*b*(3*((1-s)-(1+s)*b*b/3)*(weights@(gl*gl+gr*gr))-24*r*(weights@(gl*gr)))


def window(m,polar):
    u=np.array([1e-5,0.,0.]);r=(DATA["electron_MeV"]/m)**2
    E,w=eweights(m,0,6);s,wd=pair_grid(m,u,56);t,wt=quadrature(56,0,1)
    lin=polarization_terms(s,r,u)*(2*(1-4*r)*t)*wt
    beta=np.sqrt(1-(m/E)**2);x,wx=quadrature(48,-1,1)
    row=calculate(m,u,charges=1,order=56)
    surv=np.exp(-DATA["solar_distance_cm"]/DATA["c_cm_s"]*row["total_s"]*m/(E*beta))
    denom=(w*m/E)@surv;mean=0.
    for a,weight in zip(x,wx):
        energy=E[:,None]*(1-(1-s[None,:])*(1+beta[:,None]*a)/2)
        sigma=DATA["resolution_MeV_sqrtE"]*np.sqrt(energy)
        accepted=ndtr((WINDOW[1]-energy)/sigma)-ndtr((WINDOW[0]-energy)/sigma)
        mean+=weight/2*((w*m/E*surv)@((accepted@wd)+polar*beta*a*(accepted@lin)))
    return row["total_fiducial"]*mean/(denom*wd.sum())


def main():
    errors=[];angular=[];gr=DATA["sin2_thetaW"]
    for mass in [4.,5.1,8.]:
        r=(DATA["electron_MeV"]/mass)**2
        for s in [.16,.42,.84]:
            for gl in [gr-.5,gr+.5]:
                for pol in [-.82,0,.82]:
                    vals=[]
                    for y in [-np.sqrt(.6),0,np.sqrt(.6)]:
                        v,e=trace(s,r,gl,gr,y,pol)
                        errors.append(abs(v-e)/max(abs(e),1e-10));vals.append(v)
                    # Integration in the electron-pair frame of the actual spin density matrix.
                    obs=(vals[0]*5+vals[1]*8+vals[2]*5)/18
                    same,mixed=spectral_terms(s,r)
                    flav=np.array([1.,0,0]) if gl>0 else np.array([0.,1,0])
                    analytic=(same*(gl*gl+gr*gr)+mixed*gl*gr+pol*polarization_terms(s,r,flav))
                    angular.append(abs(obs*(.75*(1-s)*np.sqrt(1-4*r/s))-analytic)/max(abs(analytic),1e-10))
    assert max(errors)<3e-12 and max(angular)<3e-12,(max(errors),max(angular))
    control={}
    for m in [4,8,10,12]:
        pred=window(m,1);opposite=window(m,-1);iso=window(m,0)
        assert abs((pred+opposite)/(2*iso)-1)<1e-12
        given=published_window(m)
        control[m]=dict(negative_helicity=pred,opposite_helicity=opposite,isotropic=iso,
                        published=given,ratio=given/pred)
    result=dict(max_invariant_trace_error=max(errors),max_polar_moment_error=max(angular),traces=len(errors),control=control)
    write_result("solar-spin",result)
    print("SPIN",max(errors),max(angular),json.dumps(control),flush=True)


if __name__=="__main__":main()
