"""Exact future-boundary defect of the local critical horizon equation with positive added vacuum and no dust."""
import mpmath as mp
from galaxy_profiles import store
def main():
    mp.mp.dps=110;rows=[]
    for initial in ('.1','.2','.4','.6','.9','1.0','2.0'):
        L0=mp.mpf(initial);u=1/L0
        I=(u*mp.sqrt(1+u*u)+mp.asinh(u)+u*u)/2
        memory=mp.exp(-I);int_I=mp.quad(lambda z:mp.sqrt(1+z*z)+z,[0,u])
        # Direct null integration after the independent change of variable z=1/L.
        # a/L at any z follows the first-order rate equation; do not subtract a nearly equal horizon.
        def segment(z):
            return mp.quad(lambda q:mp.sqrt(1+q*q)+q,[z,u])
        def photon(z):
            return L0*mp.exp(-segment(z))*(mp.sqrt(1+z*z)+z)
        actual=mp.quad(photon,[0,u/4,u/2,3*u/4,u]);frac=(L0-actual)/L0
        leading=mp.exp(-u*u-mp.mpf('.25'))/mp.sqrt(2*u)
        assert abs(I-int_I)<mp.mpf('1e-90') and abs(frac/memory-1)<mp.mpf('1e-55') and 0<memory<mp.exp(-u*u)
        rows.append(dict(hL0=float(L0),inverse_strength=float(u),fractional_defect=float(memory),independent_direct_photon_defect=float(frac),
           upper_bound=float(mp.exp(-u*u)),relative_to_small_floor_asymptote=float(memory/leading),true_initial_horizon_in_vacuum_units=float(actual)))
    store('boundary',dict(precision_digits=110,rows=rows,scope='critical d=1, constant strictly positive independent vacuum, flat dust-free universe; compare local ODE length and actual future null radius for its geometry'))
    print('BOUNDARY',[(r['hL0'],r['fractional_defect']) for r in rows])
if __name__=='__main__':main()
