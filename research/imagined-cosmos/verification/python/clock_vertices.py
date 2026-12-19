"""Exact centre-of-mass vertices for the leading scalar and transverse-graviton channels."""
import json
from pathlib import Path
import sympy as s
V=Path(__file__).resolve().parents[1]
def main():
    x,u,A,B=s.symbols('x u A B',real=True) # u = 1/c_s^2
    # Each tuple is (energy/E, spatial vector in units of E); substitute p.n = u*x.
    dot=s.Matrix([[u,-u,-u*x,u*x],[-u,u,u*x,-u*x],[-u*x,u*x,u,-u],[u*x,-u*x,-u,u]])
    om=[1,1,-1,-1]
    def external(i):
        v=s.zeros(4,1);v[i]=1;return v
    def energy(v):return sum(om[i]*v[i] for i in range(4))
    def sp(v,w):return (v.T*dot*w)[0]
    def box(v):return energy(v)**2-sp(v,v)
    def cubic(v,w,z):return s.factor(sum((A*energy(i)*energy(j)-B*sp(i,j))*box(k) for i,j,k in [(v,w,z),(w,z,v),(z,v,w)]))
    p=[external(i) for i in range(4)];pieces=[]
    for a,b,c,d in [(0,1,2,3),(0,2,1,3),(0,3,1,2)]:
        q=p[a]+p[b];den=energy(q)**2-sp(q,q)/u
        left=cubic(p[a],p[b],-q);right=cubic(p[c],p[d],q)
        pieces.append(s.factor(left*right/den))
    amp=s.factor(sum(pieces));average=s.factor(s.integrate(amp,(x,-1,1))/2)
    from itertools import permutations
    # Both five-derivative direct contacts from expanding G(X) Box(phi) vanish on equal-energy external legs.
    q1=s.factor(sum(energy(p[i])*energy(p[j])*energy(p[k])*box(p[l]) for i,j,k,l in permutations(range(4))))
    q2=s.factor(sum(energy(p[i])*sp(p[j],p[k])*box(p[l]) for i,j,k,l in permutations(range(4))))
    tens=s.expand(1+((1+x)/2)**4+((1-x)/2)**4)
    assert q1==q2==0 and s.integrate(tens,(x,-1,1))==s.Rational(14,5)
    out={k:str(v) for k,v in dict(s=pieces[0],t=pieces[1],u=pieces[2],sum=amp,average=average,quartic_time=q1,quartic_space=q2,tensor=tens).items()}
    (V/'results/clock-vertices.json').write_text(json.dumps(out,indent=2)+'\n');print(out,flush=True)
if __name__=='__main__':main()
