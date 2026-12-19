# Odd-mode obstruction for a compact free-particle vacuum

A free periodic fermion spectrum at a negative stationary minimum cannot support a smooth small-amplitude family through two Lorentzian light cones at fixed vacuum source and odd linear resonance. This includes two- and four-polarization fields with arbitrary positive masses and any constant massless Casimir coefficient. The result concerns a circle compactification of the low-energy theory and the imposed regularity condition. It supplies no four-dimensional prediction for the observed acceleration.

## Derivation and normalization

With inverse circumference h, let D denote differentiation with respect to log h, F=h⁴C, and V=e²ˢ(F+ρ) up to a positive multiplier, with s=log(h/h₀), x=√2s. At a stationary point ρ=−F−DF/2. For r≥1, t=rm/h, the contribution to C of a periodic fermion is t²K₂(t) times its degrees of freedom divided by 2π²r⁴. Define L,S,J,K with the same weights and kernels t³K₁, t⁴K₀, t⁵K₁, t⁶K₀. Their summands are positive. For every positive mass the convergent sums and their finite derivatives converge locally uniformly; massless species give a constant in C. The recurrence d(t^νKν)/dt=−t^νKν−1 gives these normalized derivatives of F.

- d=DF/h⁴=4C+L.
- d₂=4d+2L+S.
- d₃=16d+6(2L+S)+J.
- d₄=64d+28(2L+S)+6J+K.

The AdS condition is d>0. At integer frequency n, 3+d₂/d=n² gives (n²−7)d=2L+S. The canonical potential then has √2 V‴/|V|=12(n²−3)+J/d. A regular unit linear perturbation in curvature time u is y=sin(nu)/(n sin u). At second order the regularized field Z obeys Z″+n²Z=−(g/2)sin(u)y², Z(0)=Z′(0)=0. The leading metric response starts quadratically and multiplies a first-order field derivative. At the second cone an O(amplitude²) shift of time has no quadratic effect on the regularized first-order field. For odd n, projecting by the oscillator Green function gives −g/(2n³) times the integral of sin³(nu)/sin(u) from 0 to π. The triple-angle identity and the integral of each odd sine kernel give π/2. Thus Z₂(π)=−πg/(4n³)<0. The fifth-mode bound is −1.1729210957 in this normalization. The obstruction is to a twice-differentiable, nontrivial small-amplitude family through this stationary solution. Its assumptions allow neither a changing source along the family nor a massive boson of the opposite Casimir sign.

For even n the quadratic projection vanishes. With j=J/d and k=K/d, the fourth potential derivative in well-depth units is (100n²−388+14j+k)/2. The previously derived cubic coefficient contains the positive harmonic sum plus the fourth derivative with opposite sign. The explicit n=4 positive-measure example changes sign. A continuously varied noninteger degeneracy is sufficient to refute an inequality based on positivity alone. Its large heavy weight is not a proposed Standard Model spectrum.

## Reproduction and epistemic scope

In the parent verification environment run the following from the Imagined Cosmos directory. The Lean parent module is available from the previous chapter. Build against the project-pinned Lean and mathlib.

    cd verification/lean
    mkdir -p /tmp/imagined-cosmos-oleans
    lake env lean -o /tmp/imagined-cosmos-oleans/SolarBoundary.olean SolarBoundary.lean
    lake env bash -c 'export LEAN_PATH=/tmp/imagined-cosmos-oleans:$LEAN_PATH; lean MicroCone.lean'
    cd ../..
    python verification/python/micro_replay.py
    python verification/python/micro_verify.py

The restored result records pin the inputs and sources by SHA-256. The replay uses NumPy, SciPy, mpmath and python-flint. Lean checks the moment algebra, the kernel integral implication, the residue bound, and the exact-solution algebra. Its assumptions contain the Bessel moment representation and the reduced Einstein–scalar dynamics; the kernel does not derive the particle action or validate the cosmological interpretation. Independent numerical methods here mean distinct implementations within the same project. External replication remains open.

The certificate covers both orderings, 0–0.45 eV in absolute mass, the displayed oscillation rectangles, and 2.0–3.5 × 10⁻¹¹ eV⁴ in source for three Majorana eigenstates and four massless bosonic polarizations. The all-orders Lorentzian counterexample has freely adjustable curvature and a real Euclidean cap. Inputting an absolute neutrino mass from the cosmic density consumes that density as calibration. Euclid and DESI were kept reserved. See the cumulative paper, the peer-reviewed bibliography record, the preregistered tests and the forward even-mode protocol.
