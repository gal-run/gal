# Reconstructing a periodic potential for the rolling Octic branch

A single canonical scalar can follow the rolling Octic density exactly in flat gravity with pressureless matter if its angular scale, additive constant and amplitude satisfy the relations below and the scalar occupies the required trajectory. An independently fixed positive dust normalization makes the inverse for the two density coefficients unique on that trajectory. Positive separately conserved radiation forbids an exact match by the same single cosine on any open rolling interval. The derivation extends the scalar-only solution in the existing background calculation. [Earlier reconstruction](GFT-STABILIZED-GROWTH.md) · [Protocol written before the checks](OCTIC-PERIODIC-PROTOCOL.md)

## Reconstruction

Use natural units and let \(M\) be the reduced Planck mass. Write \(m/a^3\) and \(r/a^4\) for the dust and radiation energy densities, with \(a=1\) today. Here \(C,D\) have units of energy density. The older growth note writes the corresponding coefficients of \(H^2\), which must first be multiplied by \(3M^2\). Work on an expanding interval with \(D>0\), positive scalar density and a rolling, minimally coupled, canonical field. Define \(x=Da^3\), \(v=\dot\phi\), and \(V(\phi)=U+A\cos[(\phi-\phi_*)/f]\), with \(A,f>0\). The full field period is \(2\pi f\).

Conservation of \(\rho_\phi=C-x\) requires \(v^2=x\) and \(V=C-3x/2\). Differentiation in proper time gives \(\dot v=3Hv/2\). The Klein–Gordon equation then requires \(V'=-9Hv/2\). The field curvature follows from its time derivative and the flat Friedmann and Raychaudhuri equations,

\[
V''=-\frac92\left(\dot H+\frac32H^2\right)
=\frac{9}{4M^2}\left(-C+2Da^3+\frac{r}{3a^4}\right).
\]

Pressureless matter cancels from this expression. Taking one more field derivative gives

\[
- M^2\frac{V'''}{V'}=3-\frac{2r}{3Da^7}.
\]

A single cosine requires the left side to equal the constant \(M^2/f^2\). The division is legitimate since \(vH\ne0\). For any \(r>0\) the right side differs at every pair of distinct positive scale factors. On \(1/2\le a\le1\), any constant misses at least one endpoint by \(127r/(3D)\) in this dimensionless derivative statistic. The midpoint attains that bound. A prediction for distances or measurement errors requires a separate calculation.

## The inverse with dust

At \(r=0\) the range follows directly, \(f^2=M^2/3\). Comparing \(V''=-(V-U)/f^2\) with the curvature fixes \(C=4U\). Evaluate the identity \((V-U)^2+f^2(V')^2=A^2\) along the trajectory to obtain

\[
A^2=\frac{9}{16}C^2+\frac94 Dm,\qquad
D=\frac{4(A^2-9U^2)}{9m}\quad (m>0).
\]

For a rolling branch with \(C>0\) this requires \(A>3U\). The usual cosine with its minimum set to zero has \(A=U>0\) and fails that condition. Once the offset and amplitude have been fixed by other physics, the two equations give today's density \(C-D\) in the same physical units. Specifying \(U\) is still specifying a vacuum offset. A free constant vacuum shift changes this input. For \(m=0\) the amplitude fixes \(A^2=9U^2\) and leaves \(D\) free. The case \(D=0\) is a constant-density solution outside the rolling derivation.

For \(m>0\), choose the positive-velocity branch and \(\phi=\phi_*+f\arccos[(C-3x/2-U)/A]\). The positive sine equals \(9fH\sqrt{x}/(2A)\) by the verified phase-circle identity. Differentiating the cosine on this interval gives \(\dot\phi=\sqrt{x}\), and substituting in the Klein–Gordon and Friedmann equations recovers the trajectory. Changing the initial velocity at fixed potential is physically allowed and changes the resulting density. A selection principle for the cosmological state is an additional requirement.

There is a further bound for other differentiable potentials. If \(|V'|\le S\) and the total nonradiation density is nonnegative, the Friedmann equation and \(V'=-9Hv/2\) imply \(4M^2aS^2\ge27Dr\). A finite upper bound on the slope places a lower limit on the scale factor reached by this exact rolling branch. Applying the bound at an epoch requires that the Octic description holds there.

## Response to a constant vacuum shift

Two comparisons specify what is held fixed. In the first, hold the potential amplitude and dust density fixed, shift the offset by \(s\), and rematch each universe to its exact Octic trajectory. The change in today's dark density is \(4s[1+(2U+s)/m]\) whenever both sets of coefficients lie on the rolling branch. A positive shift therefore produces a change greater than \(4s\) for \(U,m>0\). In the second, hold the same initial field value, field velocity and matter densities in both universes. The Friedmann constraint gives \(\Delta H^2=s/(3M^2)\) on that initial slice. The first response includes a change of the scalar state required to recover the exact shape. Both comparisons expose dependence on the absolute energy offset.

## Independent checks

The numerical program integrates the canonical field and momentum directly from the cosine force and Friedmann equation. Three synthetic, preselected rolling dust trajectories agreed with \(\rho_\phi=C-Da^3\) at 81 scale factors each, with maximum relative residual \(2.73\times10^{-12}\) at tight tolerance. With the same initial field and velocity, synthetic radiation produced relative residuals from 0.00124 to 0.00960. Increasing initial velocities by 20 percent at zero radiation gave 0.00717 to 0.0551. These residuals describe the stated synthetic cases. A separate calculation using 60-decimal numerical field derivatives verified the inverse-range formula at 24 points to within \(3.2\times10^{-61}\). No cosmological measurements enter the calculation. [Inputs and solver](python/octic_periodic_potential.py) · [Numerical output](results/octic-periodic-potential.json) · [Lean proofs](lean/OcticPeriodicPotential.lean)

Run \(\texttt{lake env lean OcticPeriodicPotential.lean}\) in the verification Lean environment and \(\texttt{python verification/python/octic_periodic_potential.py}\) from the project with NumPy, SciPy and mpmath available. The candidate potential and the general reconstruction method have peer-reviewed precedents. [Frieman et al., *Physical Review Letters* 75, 2077 (1995)](https://doi.org/10.1103/PhysRevLett.75.2077) · [Saini et al., *Physical Review Letters* 85, 1162 (2000)](https://doi.org/10.1103/PhysRevLett.85.1162)
