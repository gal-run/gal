"""Recover both scalar-velocity candidates from the residual stress in a material tetrad."""
from random import Random
import mpmath as mp
from scipy.special import ndtri
from core_initial import read,write
def main():
    mp.mp.dps=65;rng=Random(44627);r=lambda lo,hi:mp.mpf(str(rng.uniform(lo,hi)));err=mp.mpf(0);two=0;cases=[]
    for _ in range(220):
        enthalpy=r(.02,2);pres=r(-1,1);heat=r(-.65,.65)*enthalpy;b=r(-.8,.8);g=1/mp.sqrt(1-b*b)
        L=mp.matrix([[g,g*b],[g*b,g]]);rest=mp.matrix([[enthalpy-pres,heat],[heat,pres]]);lab=L*rest*L.T
        A=lab[0,0]+pres;j=lab[1,0];d=lab[1,1]-pres
        if abs(A)<mp.mpf('1e-12'):continue
        disc=j*j-A*d;roots=[(j+mp.sqrt(max(0,disc)))/A,(j-mp.sqrt(max(0,disc)))/A]
        err=max(err,min(abs(t-b) for t in roots),abs(disc-heat*heat));two+=int(all(abs(z)<1 for z in roots))
        if len(cases)<5:cases.append(dict(material_frame_velocity=float(b),candidates=list(map(float,roots)),normalized_flux=float(j/A),normalized_stress=float(d/A)))
    assert err<mp.mpf('1e-52') and 5<two<=220
    o=read('core-turnaround.json');rou=o['measurement'];alpha=.0027;cc=rou['speed_of_light_km_s'];v0=o['rows'][1]['minimum_supremum_km_s']
    precision=[]
    for n in (1,10,30):
        # Union bound for both tails of 2N stress estimates and the shared radius. Independent errors are unnecessary.
        z=float(ndtri(1-alpha/(2*(2*n+1))));Rlo=rou['radius_Mpc']-z*rou['radius_sigma_Mpc'];U=(v0/cc)*Rlo/rou['radius_Mpc']
        # For a smaller radius the G M/R correction grows; apply it conservatively over the same range.
        phi=1.4766250385e12/(3.08567758149e19*Rlo);phi0=phi*Rlo/rou['radius_Mpc'];U*=((1+phi0)/(1+phi))
        lower=U/(1+U*U)**.5
        precision.append(dict(resolved_bins=n,simultaneous_normal_multiplier=z,radius_lower_Mpc=Rlo,minimum_beta=lower,sigma_normalized_flux=lower/(4*z),sigma_normalized_pressure_difference=lower**2/(2*z)))
    write('frame',dict(cases=220,digits=65,max_error=float(err),two_timelike_candidates=two,examples=cases,precision=precision,assumptions='Spherical material tetrad. Positive or sign-known nonzero residual rho+Pt, known background rate and weak compactness. Simultaneous marginal Gaussian coverage plus control between radial bins; covariance of derived ratios must include the stress normalization.'))
    print('FRAME',two,float(err),precision)
if __name__=='__main__':main()
