# Does the oriented quintic action fix the dark-energy amplitude?

**Verdict.** The generated neutral sextic feeds the radial \(R^5\) force that can give a constant late-time expansion term in the one-mode clock model. It leaves the phase equation different from that of the oriented sextic. Its finite physical coefficient is undetermined by the independent matching specified so far. Two admissible effective matching conditions give different \(G\Lambda\) with the same lower vertices and clock data. A fixed-cutoff pure quintic model supplies a definite regulated graph once its microscopic inputs are specified. A unique Lorentzian continuum matching for that stricter model remains open.

## Inputs fixed before comparison

Use the oriented four-simplex vertex and its conjugate with opposite-charge propagators, an orthonormal gauge-invariant mode basis, and a normalized single condensate mode \(u\). Keep the quintic vertex normalization, the mode and volume eigenvalue \(v>0\), the nonzero scalar-clock momentum \(\pi_\chi\), and the kinetic normalization \(Z_L>0\) fixed within each comparison. The known independent matching is \(E^2=3\pi G\). The comparison fixes the condensate initial radius, its derivative and the angular charge. The integration constant in the energy equation follows from those inputs and the chosen action. The source authors treat the microscopic kernels and state parameters as inputs. The model-specific Lorentzian renormalization condition for the six-point vertex has not been supplied. No observed vacuum density enters any input or control. [Oriented action and isotropic projection, equations 16 and 38](https://arxiv.org/html/1602.05881) · [Condensate and clock dictionary, equations 2–4 and 16–17](https://arxiv.org/html/2512.11712v1)

## The two-vertex projection

Write the homogeneous quintic vertex polynomial as \(P(\phi)\), with coupling \(g\) multiplying \(P\) and \(\bar g\) multiplying its complex conjugate. In the symmetric vacuum the cross propagator is \(C_{ac}(\tau)=\langle \eta_a(\chi)\bar\eta_c(\chi')\rangle_0\), with \(\tau=\chi-\chi'\). The same-charge contractions vanish. In the expansion around \(\phi=z u+\eta\), define the symmetric matrix \(B\) by the term \(z^3\sum_{ab}B_{ab}\eta_a\eta_b\) in \(P\). Thus \(B\) includes the sum over the choices of two contracted slots of the five-valent vertex. In the one-coordinate convention \(P(\phi)=\phi^5\), \(B=10\).

At order \(|g|^2\), the second connected Euclidean cumulant has a sextic component
\[
 \Delta\Gamma_E^{(6)}
  =-|g|^2\int d\chi\,d\chi'\ z(\chi)^3\bar z(\chi')^3
       \sum_{abcd}B_{ab}\bar B_{cd}
       [C_{ac}(\tau)C_{bd}(\tau)+C_{ad}(\tau)C_{bc}(\tau)] .
\]
The factor \(1/2\) in the second cumulant cancels the two orders of the conjugate pair. The two cross contractions connect both vertices and yield a one-particle-irreducible graph with three external fields of each charge. The single-coordinate result has multiplicity \(10^2\cdot2=200\). A term \(z^6+\bar z^6\) also carries different discrete charge. The quintic action is invariant under \(z\mapsto e^{2\pi i/5}z\). At valence six only the neutral choice has charge divisible by five. These are finite-order Gaussian contractions. They need no nonperturbative Euclidean integral for an odd bare potential.

On a positive Euclidean regulated block, write \(C(p)\) for the Hermitian positive semidefinite covariance at clock frequency \(p\). The zero external frequency coefficient is nonpositive in the effective action, since it is minus the positive quadratic form of \(B\) with \(C(p)\otimes C(-p)\), integrated over \(p\) with factor \(2|g|^2\). The graph is a bilocal kernel in the clock variable before its zero-frequency projection. Identifying that projection with a local leading term requires the clock derivative expansion to apply.

For an exact finite-spin control, take the SU(2) BF four-simplex at spin \(1/2\) on all ten links, with the singlet-pair external intertwiner and both normalized invariant intertwiners on the internal legs. Fix each local pairing by the two complementary pentagons, with the invariant metric on every oriented link. Direct contraction of the 32 intertwiner assignments gives \(B=\operatorname{diag}(-5/4,1/4)\), so \(\|B\|_F^2=13/8\). This checks a nonzero gauge-invariant projection in a specific BF block. The formula above applies to the tensor of the chosen microscopic vertex. An actual EPRL evaluation requires its simplicity and edge factors. [Four-simplex vertex convention](https://arxiv.org/html/1602.05881)

For the benchmark \(C(p)=[Z_E(p^2+\mu^2)]^{-1}I\), \(\mu,Z_E>0\), the local Euclidean coefficient is \(-2|g|^2(13/8)I_P\) at loop frequency cutoff \(P\), where
\[
 I_P=\frac{1}{2\pi Z_E^2}
 \left(\frac{P}{\mu^2(P^2+\mu^2)}+\frac{\arctan(P/\mu)}{\mu^3}\right)
 \longrightarrow \frac{1}{4Z_E^2\mu^3}.
\]
The finite limit is specific to this block and propagator. The Euclidean sign and normalization do not determine the real Lorentzian coefficient. That requires the actual clock kernel, its continuation and its interacting matching.

## The radial cosmological term and the finite freedom

For a real projected Lorentzian coefficient \(c_6\), use the convention
\[
 \Gamma_L^{\rm local}=\int d\chi\,
      [-Z_L|\sigma'|^2-Z_L E^2|\sigma|^2-c_6|\sigma|^6].
\]
Variation gives \(\sigma''=E^2\sigma+\lambda|\sigma|^4\sigma\) with \(\lambda=3c_6/Z_L\). The neutral sextic produces the same radial power as the aligned oriented sextic, while its angular torque vanishes identically. It belongs to the phase-independent branch. The phase stability of the oriented branch therefore cannot be transferred to this term. This comparison is made in the local single-mode truncation. Any retained lower-power interaction or higher clock-derivative terms must be included before making a full-dynamics claim. [Neutral and oriented condensate interactions](https://arxiv.org/html/2512.11712v1)

Writing \(\sigma=R e^{i\theta}\) gives the conserved angular charge \(Q=R^2\theta'\) and
\[
 R'^2=E^2R^2+\lambda R^6/3+C-Q^2/R^2 .
\]
Thus with \(V=vR^2\) and \(\dot\chi=\pi_\chi/V\),
\[
 H^2=\frac{4\pi_\chi^2 E^2}{9v^2R^4}
     +\frac{4\pi_\chi^2\lambda}{27v^2}
     +\frac{4\pi_\chi^2 C}{9v^2R^6}
     -\frac{4\pi_\chi^2 Q^2}{9v^2R^8},
 \qquad \Lambda_\infty=\frac{4\pi_\chi^2 c_6}{3v^2 Z_L}.
\]
The \(R^{-4}\) coefficient matches \(8\pi G\rho_\chi/3\) at \(E^2=3\pi G\) with \(\rho_\chi=\pi_\chi^2/(2V^2)\). The conclusion also holds if a matching dictionary fixes \(\pi_\chi\) by a separately fixed nonzero \(Q\). With natural units, dimensionless \(R\) and canonical \([\chi]=M\), the dimensions are \([v]=M^{-3}\), \([\pi_\chi]=M^{-1}\), \([Z_L]=M\), \([c_6]=M^{-1}\), \([E^2]=[\lambda]=M^{-2}\), and \([\Lambda_\infty]=M^2\).

At the order being matched, a local-in-clock finite neutral vertex of the same two-edge boundary type preserves the imposed symmetry. For example, take the norm of the projected quadratic kernel on three remaining background factors and normalize its value on \(u\) to one in a nonzero block. Its contribution on the mode is \(\delta c_6|\sigma|^6\) in magnitude. Every derivative through order five at the symmetric background vanishes. Thus it leaves the effective two-point, its kinetic slope and the quintic matching data fixed. This is a statement about the renormalized effective action at the stated order. In bare perturbation theory, holding the effective lower-point conditions can require the corresponding independent lower-order subtractions. It does not follow that a divergent six-point counterterm is mandatory in the full microscopic theory.

One can choose \(c_1>0\) and \(c_2=2c_1\) as two finite effective coefficients while keeping \(G,Z_L,v,\pi_\chi\) and initial \(R>0,R'>0,Q\) fixed. The local radial acceleration is positive for both cases, and their late curvatures satisfy \(\Lambda_2=2\Lambda_1>0\). The integration constant \(C\) is determined separately by the same initial data. This is genuine finite matching freedom in the specified effective family. A change of subtraction convention holding the physical six-point vertex fixed just reallocates graph and finite terms and leaves \(\Lambda\) fixed.

An exact bare pure quintic definition at a specified finite cutoff would prohibit adding the independent microscopic term by definition. Its projected graph coefficient is then a function of the supplied vertex and propagator. Whether that boundary condition extends to a physical continuum theory, fixes the finite Lorentzian coefficient at independent inputs, and survives full-dynamics and radiative-stability tests is unresolved. A matching relation or a predictive continuum renormalization trajectory for the physical neutral six-point vertex would decide it. The result closes the effective branch with free matching as a scale prediction and supplies no predicted value to compare with 2.24 meV.

## Reproduction

Run from the verification directory with the existing Python environment.

    python python/gft_sextic_matching.py

The control contracts all 32 spin-half invariant assignments, independently extracts the background quadratic term, and checks the Wick moment. It checks 27 cutoff frequency integrals and 16 matched families in exact rational arithmetic, including their independent lower-order derivatives. The Lean proof unit checks the charge, radial force, matching shift and clock algebra. It does not formalize the microscopic continuum limit.
