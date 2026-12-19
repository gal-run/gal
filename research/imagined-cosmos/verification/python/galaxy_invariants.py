"""Independent integrations of radial free fall and constant-curvature branches with SI precision forecasts."""
import json
import numpy as np
import mpmath as mp
from scipy.integrate import solve_ivp
from galaxy_profiles import C,H,store
MPC=3.0856775814913673e22
YEAR=31557600.
G=6.67430e-11
M_E=510998.95069
HBAR=6.582119569509067e-16
def trajectories():
    rows=[]
    for L,dL,q1,q2 in [(1.,.22,0.,0.),(.41,-.13,.08,-.03),(.73,0.,0.,0.)]:
        state=[(.96,0.,1.5,q1),(2.1,1.65,2.08,q2)]
        for step in [.012,.006,.003]:
            bet=[];hs=[];jerk=[];snap=[]
            for r,v,m,flux in state:
                def rhs(t,y):
                    return [y[1],-(m+flux*t)/y[0]**2+(L+dL*t)*y[0]]
                kw=dict(method='DOP853',atol=5e-15,rtol=3e-14,dense_output=True)
                back=solve_ivp(rhs,(0.,-2*step),[r,v],**kw);front=solve_ivp(rhs,(0.,2*step),[r,v],**kw)
                vm2,vm1=[back.sol(t)[1] for t in (-2*step,-step)]
                vp1,vp2=[front.sol(t)[1] for t in (step,2*step)]
                a=(vm2-8*vm1+8*vp1-vp2)/(12*step)
                j=(-vm2+16*vm1-30*v+16*vp1-vp2)/(12*step**2)
                ss=(vp2-2*vp1+2*vm1-vm2)/(2*step**3)
                hs.append(v/r);bet.append(j/r+2*(v/r)*(a/r));jerk.append(j)
                snap.append((ss/a+2*a/r)/3 if abs(a)>1e-5 else None)
            recovered=(bet[0]-bet[1])/(3*(hs[0]-hs[1]))
            bias=(-q1/state[0][0]**3+q2/state[1][0]**3)/(3*(hs[0]-hs[1]))
            rows.append(dict(L=L,dL=dL,flux=[q1,q2],step=step,measured=recovered,analytic_bias=bias,
                    flux_corrected=recovered-bias,turnaround_jerk=jerk[0],expected_jerk=dL*state[0][0]-q1/state[0][0]**2,snap_recovery=snap[0]))
    assert max(abs(z['flux_corrected']-z['L']) for z in rows if z['step']==.003)<5e-7
    assert abs(rows[-1]['snap_recovery']-rows[-1]['L'])<3e-4
    return rows
def precision():
    rate=C*H*1000/MPC;L=rate**2;T=10*YEAR
    R1=.96*MPC;R2=2*MPC;delta_h=70e3/MPC
    delta_beta=3*delta_h*L;geom=np.hypot(1/R1,1/R2)
    # Equally precise independent epochs at 0, T/2, T. Leading jerk noise of velocity second differences.
    sigma_v=delta_beta/3*T*T/(4*np.sqrt(6)*geom)
    # In the acceleration annulus, errors in a1,a2 are independent; here each is from two equal precision velocities.
    factor=np.hypot(R2**2,R1**2)/(R2**3-R1**3)
    sigma_v_ann=L/3*T/(np.sqrt(2)*factor)
    return dict(Hstar_km_s_Mpc=C*H,L_s2=L,drift_1Mpc_cm_s_decade=L*MPC*T*100,
            annular_density_only_sigma_kg_m3=L/(4*np.pi*G),annular_velocity_only_sigma_cm_s=sigma_v_ann*100,
            calibrated_jerk_equal_epoch_sigma_cm_s=sigma_v*100,
            flux_difference_sigma_s3=delta_beta/3,common_mass_radii_Mpc=[.96,2.],assumed_H_difference_km_s_Mpc=70.,
            acceleration_annulus_rms_coeff_per_m=factor,baseline_years=10)
def curvature():
    mp.mp.dps=70
    Q=lambda n:mp.mpf(str(n))
    # Polynomial trace versus independent differentiation of the action.
    f=lambda x:x+x*x+7*x**3/4-3*x**4/8
    S=lambda x:2*f(x)-x*mp.diff(f,x)
    fac=lambda x:x*(x-1)*(x-2)*(3*x+2)/4
    eps=mp.mpf('1e-21');rows=[]
    for root in [mp.mpf(0),mp.mpf(1),mp.mpf(2)]:
        F=mp.diff(f,root);B=mp.diff(f,root,2);D=mp.diff(S,root);m=D/(3*B)
        plus=mp.findroot(lambda x:S(x)-eps,root);minus=mp.findroot(lambda x:S(x)+eps,root)
        response=F*(plus-minus)/(2*eps)
        assert abs(response-F/D)<mp.mpf('1e-36') and abs(S(root)-fac(root))<mp.mpf('1e-62')
        rows.append(dict(root=float(root),tensor=float(F),second=float(B),slope=float(D),mass2=float(m),tensor_relative_response=float(response)))
    assert rows[1]['mass2']<0<rows[2]['mass2']
    # First root ordering stress-test and an explicit local truncation with known derivative coefficients.
    rng=np.random.default_rng(613172);simple=upper=healthy=0;violations=[]
    for _ in range(1600):
        degree=int(rng.integers(3,9));alpha=np.r_[0.,1.,rng.uniform(-4,4,degree-1)]
        j=np.arange(len(alpha));coef=(2-j)*alpha;zeros=np.polynomial.polynomial.polyroots(coef[1:])
        roots=sorted(r.real for r in zeros if abs(r.imag)<1e-8 and r.real>1e-6)
        for i,x in enumerate(roots):
            val=np.polynomial.polynomial.polyval;F=val(x,(j*alpha)[1:]);B=val(x,(j*(j-1)*alpha)[2:]);D=F-x*B
            if F<=0 or abs(B)<1e-8 or abs(D)<1e-8:continue
            if i==0:
                simple+=1
                if D/(3*B)>0:violations.append([x,B,D])
            else:upper+=1
            if D/(3*B)>0 and B>0:
                healthy+=1
                if F/D<1-1e-10:violations.append([x,B,D])
    assert simple>200 and healthy>20 and not violations
    rate=Q(C)*Q(H)*1000/Q(MPC);X=12*(Q(HBAR)*rate/Q(M_E))**2
    required=((1-X)/X)**2
    return dict(roots=rows,random_actions=1600,positive_tensor_first_simple=simple,positive_tensor_later=upper,stable_positive_roots=healthy,violations=violations,
        quartic_scale_input='illustrative exact metric polynomial with curvature unit electron Compton mass squared; coefficients are chosen for a constructive stability counterexample, not predicted by QED',
        electron_mass_eV=M_E,reference_x=float(X),stable_H_over_reference=float(mp.sqrt(2/X)),
        required_max_series_coefficient=float(required),H_as_energy_eV=float(Q(HBAR)*rate))
def main():
    o=dict(kinematics=trajectories(),precision=precision(),curvature=curvature());store('invariants',o)
    print('INVARIANTS',o['precision'],o['curvature'],flush=True)
if __name__=='__main__':main()
