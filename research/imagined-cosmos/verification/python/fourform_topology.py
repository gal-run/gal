"""Curvature units and two independent periods on positive Einstein backgrounds."""
import json
from pathlib import Path
import mpmath as mp
import sympy as sp

def run():
    mp.mp.dps=100
    m=mp.mpf;pi=mp.pi
    # Compare geometrical radius integrals with Chern-Weil and Einstein normalizations.
    A4=8*pi**2/3;A22=16*pi**2/9
    geom=[]
    for X in (m('.0013'),m('.74'),m(7)):
        def surface(r):return 2*pi*mp.quad(lambda u:r*r*mp.sin(u),[0,pi])
        roundV=2*pi**2/X**2*mp.quad(lambda u:mp.sin(u)**3,[0,pi])
        productV=surface(1/mp.sqrt(3*X))**2
        for name,V,A,curv2,euler in [('S4',roundV,A4,24*X*X,2),
                                     ('S2xS2',productV,A22,72*X*X,4)]:
            scalar=12*X;ric2=36*X**2
            E=(curv2-4*ric2+scalar**2)*V/(32*pi**2)
            assert abs(E-euler)<m('1e-90') and abs(V*X**2/A-1)<m('1e-90')
            geom.append(dict(shape=name,X=float(X),normalized_volume=float(V*X**2),integrated_scalar=float(scalar*V),Euler_check=float(E)))
    # A normalized analytical Fubini-Study volume provides a second explicit KE example:
    # det g=(1+|z|^2)^-3 on C^2, omega=i d dbar log(1+r^2),
    # dV=4 det(g) d^4x. Ric=3g, hence X=1.
    fs=4*2*pi**2*mp.quad(lambda r:r**3/(1+r**2)**3,[0,1,mp.inf]);assert abs(fs-2*pi**2)<m('1e-90')
    ch=[]
    for d in range(1,10):
        chi=12-d;A=2*pi**2*d/9
        X=3*A/(pi*chi)
        n=pi*chi**2/(18*A)
        ch.append(dict(degree=d,Euler=chi,normalized_volume=float(A),X_over_M2_euler_flux_unit_ratio=float(X),
                     required_volume_winding_for_unit_couplings=float(n),nearest_integer_gap=float(abs(n-mp.nint(n)))))
    checked=[]
    # Choose fixed couplings once which admit exact integer sectors. They deliberately contain pi.
    for shape,A,g1 in [('S4',A4,1/(48*pi)),('S2xS2',A22,1/(32*pi))]:
        for hflux in (1,2,3,10,1000):
            n=hflux*hflux;X=3*A/(pi*hflux);V=A/X**2;J=12*X*V
            assert abs(V/(2*pi*n*g1)-1)<m('1e-90') and abs(J/(4*pi*hflux)-1)<m('1e-90')
            checked.append(dict(shape=shape,curvature_winding=hflux,volume_winding=n,X_over_M2=float(X)))
    reference=json.loads(Path('inputs/fourform/parent-scales.json').read_text())
    target=8*pi*m(str(reference['Lambda_lP_squared']))/3
    # Mbar^-2=8 pi l_P^2 and H_Lambda^2=Lambda/3 in units c=hbar=1.
    logq=lambda z:float(mp.log10(z))
    spectrum={}
    for name,A,top in [('round',A4,2),('product',A22,4),('KE_degree_one',2*pi*pi/9,11)]:
        required_m=3*A/(pi*target);required_n=A/(2*pi*target**2)
        spectrum[name]=dict(log10_required_gravitational_winding_for_unit_couplings=logq(required_m),
           log10_required_volume_winding_for_unit_couplings_mu_M=logq(required_n),
           required_e_over_hatslope_if_m_is_Euler=float(target*pi*top/(3*A)))
    # Counterexample to obtaining H from only scalar curvature: the Weyl tidal pieces differ.
    return dict(normalized_FS_volume=float(fs),explicit_geometry=geom,KE_euler_closure=ch,consistent_lattice=checked,
        target_X_over_M2=float(target),comparison=spectrum,relative_tidal_eigenvalues={'round_dS4':[1,1,1],'Nariai':[3,0,0]},
        continuous_phase_space='The first period controls V, the second controls the integral of R. Both are conditional on a compact gauge group and appropriate compact cycle. Euler identification is an extra prescription tested as a hypothesis. Euclidean fluxes use real oriented periods. Continuation of a quantum path integral can introduce phases.',
        minimal_unit_benchmark='For mu=M and both slope/charge ratios equal to one, the round case requires 48*pi*n=m^2, the KE case 4*pi*d*n=m^2. Neither has a pair of positive integer solutions. A compatible normalization allows every integer in the exhibited family.')
if __name__=='__main__':print(json.dumps(run(),indent=2))
