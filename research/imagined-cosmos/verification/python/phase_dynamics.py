"""Homogeneous canonical phase plus a collisionless, adiabatic equal-occupation neutrino background.
Time in H0^-1. All Friedmann density entries are fractions of the present critical density.
"""
import numpy as np
from scipy.integrate import solve_ivp
from numpy.polynomial.legendre import leggauss
from phase_matrix import Phase,reference,INPUT,save

class Background:
    def __init__(self,order,f,quadrature=80):
        self.m=Phase(order);self.s=self.m.match(self.m.cos);self.f=f
        self.critical=reference()/INPUT["comparison_only"]["Omega_Lambda"]
        z,w=leggauss(quadrature);u=(1+z)/2
        self.q=u*u/(1-u);self.dq=w/2*(2*u-u*u)/(1-u)**2*self.q
        self.p=44*u;self.nweight=w*22*self.p**2/(np.exp(self.p)+1)/np.pi**2
        self.Tnu=1.6764e-4;self.gamma=5.45e-5
        self.dust=1-self.gamma-INPUT["comparison_only"]["Omega_Lambda"]-self.neutrino(0,self.m.theta)[0]
    def vacuum(self,theta):
        m=self.m;s=self.s;scale=m.scale+s
        q=self.q*scale
        # The laboratory polynomial is a product of known positive roots.
        P=np.prod(q[:,None]+s+m.offset,axis=1)+(np.cos(theta)-m.cos)*m.B
        fact=2*scale**2/(32*np.pi**2*self.critical)
        val=fact*np.dot(self.dq,np.log1p(m.B*(1-np.cos(theta))/P))
        der=fact*np.dot(self.dq,m.B*np.sin(theta)/P)
        return val,der
    def neutrino(self,N,theta):
        m=self.m;A=m.A(theta,self.s);lam,vec=np.linalg.eigh(A)
        Ap=np.zeros_like(A);Ap[2,0]=1j*A[2,0];Ap[0,2]=Ap[2,0].conjugate()
        dl=np.sum(vec.conj()*(Ap@vec),axis=0).real
        temp=self.Tnu*np.exp(-N);p=temp*self.p[:,None];E=np.sqrt(lam+p*p)
        norm=temp**3/self.critical
        return tuple(norm*np.dot(self.nweight,f.sum(axis=1)) for f in (E,p*p/(3*E),dl/(2*E)))
    def state(self,N,theta,v):
        pot,force=self.vacuum(theta);nu,pnu,snu=self.neutrino(N,theta)
        k=self.f**2*v*v/6;rad=self.gamma*np.exp(-4*N);dust=self.dust*np.exp(-3*N)
        total=k+pot+nu+dust+rad;P=k-pot+pnu+rad/3
        return np.sqrt(total),1.5*(1+P/total)-1,-3*np.sqrt(total)*v-3*(force+snu)/self.f**2,total,P,k,pot
    def run(self):
        start=[0,self.m.theta,0.]
        def time_rhs(t,state):
            N,theta,v=state;h,q,dv,*_=self.state(*state)
            return [h,v,dv]
        def efold_rhs(N,state):
            theta,v,t=state;h,q,dv,*_=self.state(N,theta,v)
            return [v/h,dv/h,1/h]
        def first_stop(t,state):return self.state(*state)[1]
        first_stop.direction=1
        a=solve_ivp(time_rhs,[0,2],start,method="DOP853",rtol=2e-10,atol=2e-12,dense_output=True,events=first_stop)
        b=solve_ivp(efold_rhs,[0,a.y[0,-1]],start[1:]+[0.],method="RK45",rtol=5e-10,atol=1e-12,dense_output=True)
        assert a.success and b.success
        rows=[]
        for t in np.linspace(0,2,121):
            N,theta,v=a.sol(t);theta2,v2,t2=b.sol(N)
            np.testing.assert_allclose([theta,v,t],[theta2,v2,t2],rtol=2e-7,atol=3e-8)
            H,q,dv,total,P,k,U=self.state(N,theta,v)
            eps=2e-6
            s0=np.array([N,theta,v]);rhs=np.array([H,v,dv])
            slope=(self.state(*(s0+eps*rhs))[3]-self.state(*(s0-eps*rhs))[3])/(2*eps)
            np.testing.assert_allclose(slope,-3*H*(total+P),atol=2e-8,rtol=2e-6)
            rows.append([t,N,theta,q,(k-U)/(k+U),np.cos(theta)])
        return dict(columns=["t_H0","log_a","theta","q","w_scalar","cos_theta"],trajectory=rows,
                    first_acceleration_exit_H0=float(a.t_events[0][0]) if len(a.t_events[0]) else None,
                    dust_today=self.dust,neutrino_today=self.neutrino(0,self.m.theta)[0])
def main():
    result={}
    for f in (.1,.3,1.,3.):
        b=Background("inverted",f);r=b.run()
        h,q,*_=b.state(0,b.m.theta,0)
        np.testing.assert_allclose(h,1,rtol=1e-11)
        np.testing.assert_allclose(b.vacuum(b.m.theta)[0],reference()/b.critical,rtol=1e-10)
        np.testing.assert_allclose(b.neutrino(.6,-1.9),Background("inverted",f,112).neutrino(.6,-1.9),rtol=1e-11)
        print("DYNAMICS",f,q,r["first_acceleration_exit_H0"],r["trajectory"][-1],flush=True)
        result[str(f)]=r
    m=Phase("inverted");s=m.match(m.cos);A=m.A(m.theta,s)
    alt=[]
    for h in (.0,.2,.8,1.4):
        c=np.cos(h);k=np.sin(h);R=np.array([[c,k,0],[-k,c,0],[0,0,1]]);B=R@A@R.T
        np.testing.assert_allclose(np.linalg.eigvalsh(B),np.linalg.eigvalsh(A),atol=1e-16)
        alt.append([h,np.linalg.norm(B-A),np.angle(B[0,1]*B[1,2]*B[2,0])])
    assert alt[-1][1]>1e-4 and abs(alt[-1][2]-alt[0][2])>.01
    save("dynamics",dict(models=result,isospectral_control=alt,
         assumptions="Flat illustrative future, at rest at measured phase today. Cold matter chosen for flatness, photons fixed, Tnu0=1.6764e-4 eV, standard equal relic occupations. f and initial velocity free. No cosmological perturbation likelihood."))
if __name__=="__main__":main()
