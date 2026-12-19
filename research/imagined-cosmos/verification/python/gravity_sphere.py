"""Contract the Ricci tensor of a four-sphere and vary its Euclidean action independently."""
import json
import sympy as s
def run():
    r,c=s.symbols("r Lambda",positive=True)
    u,v,w,z=coord=s.symbols("u v w z",real=True)
    metric=s.diag(r*r,r*r*s.sin(u)**2,r*r*s.sin(u)**2*s.sin(v)**2,r*r*s.sin(u)**2*s.sin(v)**2*s.sin(w)**2)
    G={}
    for i in range(4):
        for j in range(4):
            for k in range(4):
                val=(s.diff(metric[i,j],coord[k])+s.diff(metric[i,k],coord[j])-s.diff(metric[j,k],coord[i]))/(2*metric[i,i])
                if val!=0:G[i,j,k]=s.trigsimp(val)
    def gamma(i,j,k):return G.get((i,j,k),0)
    # Evaluate after differentiating, at a regular point with exact trigonometric entries.
    at={u:s.pi/3,v:s.pi/4,w:s.pi/6,z:0}
    ric=s.zeros(4)
    for i in range(4):
        for j in range(4):
            raw=sum(s.diff(gamma(k,i,j),coord[k])-s.diff(gamma(k,i,k),coord[j])
                    +sum(gamma(k,k,l)*gamma(l,i,j)-gamma(k,j,l)*gamma(l,i,k) for l in range(4)) for k in range(4))
            ric[i,j]=s.simplify(raw.subs(at))
    g=metric.subs(at);assert ric==3*g/r**2
    scalar=s.trace(g.inv()*ric);volume=s.Rational(8,3)*s.pi**2*r**4
    action=volume*(-scalar+2*c);station=s.solve(s.diff(action,r),c)[0]
    assert station==3/r**2
    coef=s.simplify(24*s.pi/s.sqrt(volume.subs(r,s.sqrt(3/c)))/c)
    alt=s.simplify(24*s.pi/s.sqrt(volume.subs(r,3/s.sqrt(c)))/c)
    return dict(curvature=str(scalar),stationary_cosmological_constant=str(station),
        cosmological_constant_times_radius_squared=float(station*r*r),coeff_Einstein=float(coef),coeff_printed_CDT=float(alt),
        ratio=float(coef/alt),independent_volume_integration=float(s.integrate(s.sin(u)**3,(u,0,s.pi))*2*s.pi**2),
        stationarity_of_printed_radius=str(s.simplify(s.diff(action,r).subs(c,9/r**2))))
if __name__=="__main__":print(json.dumps(run(),indent=2))
