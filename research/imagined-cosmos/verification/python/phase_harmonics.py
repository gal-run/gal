"""Threshold and gapped Fourier transforms of the finite neutrino determinant."""
import numpy as np
import mpmath as mp
from scipy.special import roots_laguerre
from scipy.optimize import brentq
from phase_matrix import Phase,reference,save

def spectrum(m,s,threshold,spin=2):
    e=m.eigen(np.pi,s);T=sum(e);S=e[0]*e[1]+e[1]*e[2]+e[2]*e[0]
    Dmin=0. if threshold else np.prod(e)
    k0=2*np.arcsinh(np.sqrt(Dmin/(2*m.B)))
    def scaled(n,N):
        # Integrate by parts, invert the monotone cubic, then shift the exponential.
        u,w=roots_laguerre(N);v=u/(2*n)
        R=2*m.B*np.sinh(k0+v)*np.sinh(v)
        def root(r):
            hi=min(r/S,np.cbrt(r))*(1+1e-13)
            return brentq(lambda x:x*((x+T)*x+S)-r,0,hi,xtol=1e-32,rtol=3e-15)
        q=np.array([root(r) for r in R]);power=5 if threshold else 3
        return spin/(32*np.pi**2)*n**(power-1)*np.dot(w,q*q)
    p=5 if threshold else 3
    limit=3*spin/(4*np.pi**2)*(m.B/(2*S))**2 if threshold else spin/(16*np.pi**2)*(m.B*np.sinh(k0)/S)**2
    # Direct angular transform from the eigenvalue potential (independent of the cubic inversion).
    N=2048; angles=np.arange(N)*2*np.pi/N
    def eigen_potential(a):
        roots=m.eigen(a,s)
        y=roots[roots>1e-19]
        return -spin/(64*np.pi**2)*sum(y*y*np.log(y/m.scale))
    direct=(2*np.fft.rfft([eigen_potential(a) for a in angles])/N).real
    if not threshold:
        mp.mp.dps=55
        angles_mp=[2*mp.pi*j/256 for j in range(256)]
        values=[]
        for ang in angles_mp:
            A=mp.matrix(3)
            for i in range(3):A[i,i]=mp.mpf(float(m.diag[i]))+mp.mpf(float(s))
            A[0,1]=A[1,0]=mp.mpf(float(m.a));A[1,2]=A[2,1]=mp.mpf(float(m.b))
            A[2,0]=mp.mpf(float(m.c))*mp.exp(1j*ang);A[0,2]=mp.conj(A[2,0])
            eig=mp.eighe(A,eigvals_only=True)
            values.append(-spin/(64*mp.pi**2)*sum(v**2*mp.log(v/m.scale) for v in eig))
        for n in range(1,9):
            direct[n]=float(2*sum(v*mp.cos(n*x) for v,x in zip(values,angles_mp))/len(values))
    compare=[]
    for n in range(1,9):
        a=(-1)**n*scaled(n,64)*np.exp(-n*k0)/n**p
        if abs(a)>1e-17*reference():
            tol=max(1e-20*max(abs(direct[0]),reference()),1e-6*abs(a),2e-25)
            assert abs(a-direct[n])<tol,(n,a,direct[n],tol)
        compare.append([n,a,direct[n]])
    data=[]
    for n in (16,32,64,128,256,512,1024,2048):
        y=scaled(n,64);np.testing.assert_allclose(y,scaled(n,40),rtol=3e-11)
        data.append([n,y/limit])
    assert abs(data[-1][1]-1)<.004
    return dict(kappa=k0,coefficient_eV4=limit,scaled_sequence=data,Fourier_low=compare,
                light_curvature_eV2=m.B/(2*S),cusp_coefficient_eV4=-spin/(64*np.pi**2)*(m.B/(2*S))**2)
def cusp_check(m):
    mp.mp.dps=65
    a,b,c=[mp.mpf(float(x)) for x in m.eigen(np.pi,m.shift)];a=mp.mpf(0)
    T=b+c;S=b*c;B=mp.mpf(float(m.B));g=2;L=B/(2*S)
    rows=[]
    for h in map(mp.mpf,["0.01","0.001","0.0001","0.000001"]):
        D=2*B*mp.sin(h/2)**2
        z=mp.findroot(lambda u:u*(u*u-T*u+S)-D,D/S)
        r=z/(h*h*L)
        # After subtraction of the analytic fourth-order term, directly test the log coefficient.
        sing=-g/(64*mp.pi**2)*z*z*mp.log(z/L)
        pred=-g/(64*mp.pi**2)*L**2*h**4*mp.log(h*h)
        rows.append([float(h),float(r),float(sing/pred)])
    assert abs(rows[-1][2]-1)<1e-10
    return rows
def main():
    result={}
    for o in ("normal","inverted"):
        m=Phase(o);a=spectrum(m,m.shift,True);b=spectrum(m,m.shift+.0001,False)
        result[o]=dict(threshold=a,gapped=b,light_check=cusp_check(m))
        print("HARMONIC",o,a["light_curvature_eV2"],a["cusp_coefficient_eV4"],a["scaled_sequence"][-1],b["kappa"],b["scaled_sequence"][-1])
    save("harmonics",result)
if __name__=="__main__":main()
