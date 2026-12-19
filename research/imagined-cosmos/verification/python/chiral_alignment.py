"""Finite-strange-mass vacuum alignment and its accessible complex angular singularity."""
import json
import mpmath as mp
from chiral_harmonics import inputs,parts

def angular_spectrum(z,rs,A,samples,limit):
    # Use the lightest-quark phase alpha as integration variable. theta(alpha) is strictly monotonic.
    total=[mp.mpf(0)]*(limit+1)
    for j in range(samples//2+1):
        alpha=2*mp.pi*j/samples
        s=mp.sin(alpha); c=mp.cos(alpha)
        d=mp.asin(z*s); heavy=mp.asin(z*s/rs); theta=alpha+d+heavy
        cd=mp.sqrt(1-(z*s)**2);ch=mp.sqrt(1-(z*s/rs)**2)
        jac=1+z*c/cd+z*c/(rs*ch)
        energy=-A*(z*c+cd+rs*ch)
        weight=(1 if j in (0,samples//2) else 2)*2*energy*jac/samples
        co=mp.cos(theta); prev=mp.mpf(1);cur=co
        for n in range(1,limit+1):
            total[n]+=weight*cur
            prev,cur=cur,2*co*cur-prev
    return total

def aligned_direct(theta,z,rs,A):
    # Independent minimization: eliminate light and down phases, solve for strange phase.
    def d1(s):
        u=theta-s; D=mp.sqrt(1+z*z+2*z*mp.cos(u))
        return rs*mp.sin(s)-z*mp.sin(u)/D
    def d2(s):
        u=theta-s; D=mp.sqrt(1+z*z+2*z*mp.cos(u))
        return rs*mp.cos(s)+z*mp.cos(u)/D+z*z*mp.sin(u)**2/D**3
    s=mp.mpf(0)
    for _ in range(9):s-=d1(s)/d2(s)
    assert abs(d1(s))<mp.mpf('1e-112') and abs(s)<=mp.asin(z/rs)+mp.mpf('1e-110')
    return -A*(mp.sqrt(1+z*z+2*z*mp.cos(theta-s))+rs*mp.cos(s))

def branch(z,rs):
    def b(j):return mp.asinh(j/z)-mp.asinh(j)-mp.asinh(j/rs)
    def slope(j):return 1/mp.sqrt(j*j+z*z)-1/mp.sqrt(j*j+1)-1/mp.sqrt(j*j+rs*rs)
    jstar=mp.findroot(slope,(mp.mpf('.001'),rs),solver='bisect',verify=False,maxsteps=500)
    assert abs(slope(jstar))<mp.mpf('1e-110') and mp.diff(b,jstar,2)<0
    return float(jstar),float(b(jstar)),float(mp.diff(b,jstar,2))

def main():
    mp.mp.dps=135;p=inputs();z=p['quark_ratio'];m=p['m_pi_MeV'];f=p['f_pi_MeV'];obs=p['observed_density_eV4']
    A=m*m*f*f/(1+z);F=mp.mpf(10)**24;e=p['ell7_published']
    scenarios=[('strange_mass_fixed',p['strange_over_light']*(1+z)/2),
               ('matched_to_measured_ell7',f*f*(1+z)/(8*m*m*e))]
    out=[]
    for name,rs in scenarios:
        ell=f*f*(1+z)/(8*m*m*rs)
        coarse=angular_spectrum(z,rs,A,768,190)
        fine=angular_spectrum(z,rs,A,1024,190)
        discrepancy=max(abs(coarse[n]/fine[n]-1) for n in range(5,191))
        assert discrepancy<mp.mpf('1e-50'),float(discrepancy)
        js,b,second=branch(z,rs); rows=[]
        for n in range(5,191):
            lo,_,pole,_=parts(n,z,ell,p)
            # Isolate the measured heavy-phase contribution by using matching tree-level LO and pole.
            rows.append(dict(N=n,width_first_harmonic_over_observed=float(2*n*F*abs(fine[n])/obs),
                             exact_over_LO=float(fine[n]/lo),expanded_over_LO=float((lo+pole)/lo),
                             effective_log_slope=float(-mp.log(abs(fine[n]/fine[n-1])))))
        nearest=min(rows,key=lambda x:abs(mp.log(x['width_first_harmonic_over_observed'])))
        checks=[]
        for n in (8,120,121,nearest['N']):
            signed=mp.fsum(aligned_direct(2*j*mp.pi/n,z,rs,A)-aligned_direct((2*j+1)*mp.pi/n,z,rs,A) for j in range(n))
            approx=2*n*mp.fsum(fine[k] for k in range(n,191,2*n))
            err=abs(signed/approx-1)
            assert err<mp.mpf('1e-32'),(n,float(err))
            checks.append(dict(N=n,direct_signed_eV4=float(signed*F),relative_error=float(err)))
        # Physical mass model; matched variant tests a specific completion of one chiral term.
        pole_coeff=2*m**4*((1-z)/(1+z))*ell
        identity=A*z*z/(2*rs)
        assert abs(identity/(m**4*4*z*z/(1+z)**2*ell)-1)<mp.mpf('1e-117')
        # Large-mass convergence directly on the real angle theta=1.
        t=mp.mpf(1);D=mp.sqrt(1+z*z+2*z*mp.cos(t));approx0=-A*(rs+D)
        errs=[]
        for mult in (1,2,4,8):
            R=rs*mult; lead=-A*(R+D);d7=-A*z*z*mp.sin(t)**2/(2*R*D**2)
            errs.append(float(abs(aligned_direct(t,z,R,A)-lead-d7)*R*R/A))
        out.append(dict(name=name,ms_over_md=float(rs),matched_ell7=float(ell),two_flavour_strip=float(-mp.log(z)),
                        axis_fold_imaginary_angle=b,current_at_fold=js,fold_second_derivative=second,
                        quadrature_grid_relative_error=float(discrepancy),sampled_modes=[5,190],
                        direct_checks=checks,nearest=nearest,spectrum=rows,scaled_second_order_remainders=errs,
                        matched_pole_prefactor_MeV4=float(pole_coeff)))
    print(json.dumps(dict(scenarios=out),indent=2))
if __name__=='__main__':main()
