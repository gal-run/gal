# The acceleration scale with three scalar reference coordinates

## Abstract

We extend the compact SU(2) BF spectator calculation to one scalar clock and three translation-invariant scalar reference coordinates. At order $|g|^2$, a quadratic rod dispersion produces a logarithmically divergent neutral six-point coefficient. Sharp and Gaussian rod cutoffs give the same logarithmic slope and a calculable finite difference. The zero-frequency subtraction cancels the divergence and gives the same spectral shape in either scheme. Homogeneous cell normalization cancels the coordinate volume in the conditional Friedmann equation. Two finite six-point matching conditions give different positive asymptotic curvatures at the same lower-order inputs, subtracted spectrum and scalar clock density. A family of finite higher-derivative dispersions exhibits scale dependence even with a vanishing bare sextic in each member.

## Scalar reference fields and the spectator loop

Scalar reference fields have been used to construct coordinates and define an effective metric in group field theory [1]. We use this choice to specify a Euclidean benchmark. Retain the two compact BF spectator blocks from the earlier clock calculation, with $(\mu_s,\|B_s\|^2_F)=(1,1/16),(2,5/64)$. Add three translation-invariant real scalar coordinates $\mathbf x$, with a pointwise interaction in the clock and rods. For a clock momentum $p$ and rod momentum $\mathbf k$, stipulate the free covariance

$$
C_s(p,\mathbf k)=\frac{1}{Z(p^2+\mu_s^2+\alpha|\mathbf k|^2)},\qquad Z,\alpha>0 .
$$

This is a specific Gaussian dispersion. Its coefficients and the fixed nonzero oriented quintic coupling $g$ are assumed known through the lower-order matching. The large-momentum dispersion is part of the benchmark. At zero external rod momentum the two-vertex contraction contributes $-c_{6,\mathrm{loop}}(\Omega)$ to the Euclidean action density, with $c_{6,\mathrm{loop}}(\Omega)=2|g|^2\sum_s\|B_s\|_F^2 I_s(\Omega)$. The frequency integral gives

$$
\int_{\mathbb R}\frac{dp}{2\pi}\, C_s(p+\Omega/2,\mathbf k)C_s(p-\Omega/2,\mathbf k)
=\frac{1}{Z^2 E_s(\Omega^2+4E_s^2)},\qquad E_s^2=\mu_s^2+\alpha |\mathbf k|^2 .
$$

A sharp radial rod cutoff $P$ gives

$$
I_{s,P}(0)=A\big[\operatorname{asinh}(b_s)-b_s/\sqrt{1+b_s^2}\big],\qquad
A=\frac{1}{8\pi^2 Z^2\alpha^{3/2}},\quad b_s=\frac{\sqrt\alpha P}{\mu_s}.
$$

The bracket is $\log(2b_s)-1+O(b_s^{-2})$. A Gaussian weight $\exp[-(|\mathbf k|/P)^2]$ on the rod integral gives the same coefficient of $\log P$. To obtain the finite difference, put $u=|\mathbf k|/P$. The rescaled radial integrand tends to $A/u$ and is bounded above by it. The difference of the weights is $O(u^2)$ near zero and exponentially small above one. The limiting Gaussian-minus-sharp difference is therefore $A\int_0^\infty [\exp(-u^2)-\mathbf 1_{u\leq 1}]\,du/u=-A\gamma_{\mathrm E}/2$, where $\gamma_{\mathrm E}$ is Euler's constant. Summing over the compact blocks, the coefficient of $\log P$ in $c_{6,\mathrm{loop}}$ is $9|g|^2/(256\pi^2 Z^2\alpha^{3/2})$. In the clock calculation without rods the corresponding integral is finite and gives $37|g|^2/1024$ at unit $Z$ and the same gaps. [Clock calculation](GFT-SIX-POINT-CLOCK.md)

Let $-c_{6,\mathrm{bare}}(P)$ denote the local six-point term in the same Euclidean action convention. Holding the lower-order data fixed at this order, cutoff independence imposes that $c_{6,\mathrm{bare}}(P)+c_{6,\mathrm{loop}}(0)$ tends to a finite value. This fixes the logarithmic term in $c_{6,\mathrm{bare}}$ and the compensating shift between schemes. The common physical matching value remains a free constant of this condition. A coefficient set to zero at every cutoff cannot yield a finite amplitude for the quadratic benchmark at fixed nonzero $g$.

Combining the propagators with a Feynman parameter $x$ and shifting the clock momentum replaces $\mu_s^2$ by $\mu_s^2+x(1-x)\Omega^2$ in the static integral. Subtraction then gives

$$
I_{s,\infty}(\Omega)-I_{s,\infty}(0)
=-\frac A2\int_0^1 \log\!\left[1+\frac{x(1-x)\Omega^2}{\mu_s^2}\right]\,dx.
$$

The directly subtracted radial integrand falls as $k^{-3}$ at high $k$, so the sharp and Gaussian limits agree. A frequency-independent finite six-point term drops out of this spectrum. Higher derivative six-point operators would affect the spectrum and would require their own matching if included.

## Homogeneous cell and physical units

A constant mode normalized on a cell of rod-coordinate volume $\mathcal V_C$ is $u_C=\mathcal V_C^{-1/2}$. For a local density coefficient $\bar c_6$, the condensate field $z u_C$ gives the reduced coefficient $c_{6,C}=\bar c_6/\mathcal V_C^2$ by integrating the sixth power of $u_C$. The finite periodic box reproduces this factor when the local density is extracted in the continuum rod limit. Each vertex with three external backgrounds gives a factor $\mathcal V_C^{-3/2}$, and the pair yields $\mathcal V_C^{-3}\sum_{\mathbf k}$. Replacing the momentum sum per unit volume by its continuum integral gives the same $\mathcal V_C^{-2}$. At finite box size the summed density can have additional size dependence. For related work on the choice of homogeneous volume and its relation to refined geometry, see [2].

The local Lorentzian radial truncation uses $V=vR^2$, with $R=|z|$, volume per quantum $v>0$ and kinetic normalization $Z_L>0$. The canonical scalar clock has $\dot\chi=\pi_\chi/V$. In the normalization that matches the scalar-clock Friedmann term via $E^2=3\pi G$, the conditional asymptotic curvature is

$$
G\Lambda_\infty=\frac{4G\,\bar c_{6,L}}{3v^2Z_L}
\left(\frac{\pi_\chi}{\mathcal V_C}\right)^2.
$$

The subscript $L$ denotes a finite matched Lorentzian density. The Euclidean graph supplies no continuation rule here. For the same homogeneous state, changing the cell size by $n>0$ sends $R$ to $\sqrt n R$, $V$ and $\pi_\chi$ to $nV$ and $n\pi_\chi$, and $c_{6,C}$ to $n^{-2}c_{6,C}$. Thus $G\Lambda_\infty$ is invariant under cell choice. The equality uses fixed rod units and scalar normalization. A change of units must transform the density and fields together. The value of the scalar charge density of the physical state remains an input.

At fixed $G,v,Z_L,\pi_\chi/\mathcal V_C$, two positive physical choices $\bar c_{6,L}$ and $2\bar c_{6,L}$ reproduce the same lower-order data at this order. A finite local difference is allowed by the symmetry and drops out of the zero-frequency subtraction. They give a factor of two in $G\Lambda_\infty$ in the conditional local dynamics. A regulator change with the same matched physical coefficient leaves that prediction invariant. The finite quadratic spectator dynamics studied earlier exclude a positive constant proper-time Hubble rate under their separate hypotheses. The existence and stability of a full Lorentzian branch remain open. An interacting single-mode cosmology can use the observed dark-sector ratio to constrain microscopic combinations [3]. The question here is whether they can be fixed independently of that ratio.

## Finite higher-derivative control

Consider a different Gaussian dispersion with $E_{s,\ell}^2=\mu_s^2+\alpha k^2+\alpha\ell^2 k^4$ for $\ell>0$. This preserves the assumed normalization, gap, quadratic rod slope and quintic coupling. Its zero-frequency loop converges since the radial integrand falls as $k^{-4}$. The integral is strictly decreasing in $\ell$ because it is positive and its integrand decreases at each nonzero $k$. Continuity follows by domination on every compact positive interval in $\ell$. As $\ell$ tends to zero, monotone convergence gives the divergent quadratic result. As $\ell$ tends to infinity, dominated convergence using a fixed positive $\ell$ bound gives zero. Thus fixing a vanishing bare sextic separately in each finite model still permits every positive Euclidean loop magnitude when the higher-derivative parameter is free.

For the compact gaps and weights above with $Z=\alpha=1$, the six sample values are

| Quartic length $\ell$ in benchmark rod units | Euclidean loop density divided by $|g|^2$ |
| ---: | ---: |
| 0.125 | 0.0044209398 |
| 0.25 | 0.0026687987 |
| 0.5 | 0.0014152397 |
| 1 | 0.00066074629 |
| 2 | 0.00027762967 |
| 4 | 0.00010833757 |

The first coefficient is 40.8 times the last. The parameters are illustrative model inputs.

The members of this family can differ in higher derivatives of the two-point function and in their frequency-dependent six-point response. Their purpose here is to isolate the dependence on independently unmeasured ultraviolet data. A microscopic prediction would need to fix this data or supply a physical condition for the finite neutral six-point coefficient. It would also need to specify the reference-clock state and show that the corresponding Lorentzian dynamics support the proposed expansion.

## Reproduction

The independent clock quadratures reproduce the residue integral in 36 cases to at most 4.4e-16 relative error. The 9 sharp static integrals agree to 4.4e-16 relative error. For cutoffs 16384 and 32768, the maximum relative error in the log slope is 4.1e-07, and the maximum error in the finite regulator offset is 3.7e-07 in slope units. The 12 direct infinite-cutoff spectral integrals agree with the Feynman parameter expression to 1.9e-16 in slope units. The largest error in the finite-cutoff spectral comparisons is 2.4e-07 in the same units. Exact arithmetic verifies cell invariance at 5 cell sizes.

Run from the project research directory with SciPy and SymPy available.

~~~sh
python verification/python/gft_rod_scale.py /tmp/gft-rod-scale.json
~~~

[Measured controls and input grid](results/gft-rod-scale.json)

## References

1. S. Gielen and L. Mickel, *Reconstructing the metric in group field theory*, Class. Quantum Grav. **41**, 165002 (2024). [arXiv:2312.10016](https://arxiv.org/abs/2312.10016)
2. S. Gielen and D. Oriti, *Quantum cosmology from quantum gravity condensates: cosmological variables and lattice-refined dynamics*, New J. Phys. **16**, 123004 (2014). [arXiv:1407.8167](https://arxiv.org/abs/1407.8167)
3. A. Calcinari et al., *Emergent dark sector in group field theory cosmology* (2026). [arXiv:2609.04328](https://arxiv.org/abs/2609.04328)
