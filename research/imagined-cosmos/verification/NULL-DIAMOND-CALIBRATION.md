# Null-cone amplitudes and a curvature measurement with a clock

Chandrasekaran proposes a quantization of four-dimensional vacuum gravity using data on intersecting null cones. The construction supplies a way to prepare normalized states and compare boundary observables at specified affine displacements. Just after Eq. (3.2), the trace of the multiplier in the action is fixed by $\epsilon^{\mu\nu\rho\sigma}\Phi_{\mu\nu\rho\sigma}=4\Lambda$. Appendix C.1 also holds $\Lambda$ fixed when varying the boundary data. Its normalization of a graviton pair observable is a concrete comparison for emergent geometry. The value of $\Lambda$ is an input in this construction. We treat the November 25, 2026 manuscript as a preprint. The arXiv record listed no journal reference on November 26. Earlier peer-reviewed work derives classical null-boundary charges. [Chandrasekaran, preprint, Sections 3–4 and Appendix C](https://arxiv.org/html/2611.34924v1) · [Chandrasekaran, Flanagan and Prabhu, *JHEP* 11, 125 (2018)](https://doi.org/10.1007/JHEP11(2018)125)

## A finite graviton overlap and the moments needed for matching

Fix a corner area $\mathscr A$, one real angular harmonic and one polarization. In the preprint's Gaussian state let $s=\mathscr A/(4G_N\hbar)$. Two quadratic insertions, with a specified relative boundary phase, give its Eq. (4.33),
$$
 \mathcal{P}(s)=\frac{1}{2s^2}\sum_{k=1}^{\infty}\frac{e^{-2ik/s}}{k^2}
             =\frac{\mathrm{Li}_2(e^{-2i/s})}{2s^2}.
$$
We summed 32,768 radial modes at each of five areas and independently integrated the logarithmic derivative of the dilogarithm. The difference was at most $1.22\times10^{-10}$ in absolute amplitude. Summation by parts bounds the absolute truncation error by $[2s^2(N+1)^2|\sin(1/s)|]^{-1}$ away from resonant phase. The absolute-sum bound $1/(2s^2N)$ holds at all areas. The large-area imaginary part obeys $s^3\operatorname{Im}\mathcal{P}+\log s\longrightarrow\log 2-1$. This verifies the stated example of a finite sum with a nonuniform weak-gravity expansion.

The spectral calibration of our condensate benchmark needs moments of a canonically normalized spatial coordinate. A possible identification can be tested directly. Assign the radial pair its source frequency $2k\omega_1$ and its squared matrix element $1/(2s^2 k^2)$. The first energy-weighted moment then grows as $\sum_{k\le N}1/k$ and the fifth grows as $\sum_{k\le N}k^3$. Thus the finite pair overlap alone cannot be inserted into our coupling sum rule. If a normalized observable weights each pair amplitude by $f_k=O(k^{-\beta})$, a falloff with $\beta>2$ suffices for the fifth moment. For $|f_k|$ asymptotic to a nonzero constant times $k^{-\beta}$ this threshold is necessary. The replay varies an exponential smearing and checks three moments against their exact sums. The actual boundary unitary prescribes phases. Identifying this generator with a cosmological clock and projecting the timelike composite require additional physics. The preprint's observable and the proposed moment match have different convergence requirements. [Pair sum and moment replay](results/null-diamond-calibration.json)

## What a classical causal diamond measures

Two timelike-separated events on a geodesic define a causal diamond. Its waist is the two-sphere where the future cone of the earlier event meets the past cone of the later event. For proper time separation $\tau$ in four-dimensional de Sitter space, a radial light ray in the static patch gives
$$
 R_*=\frac{\tanh(H\tau/2)}{H},\qquad
 \frac{A}{\pi\tau^2}=\left[\frac{\tanh(H\tau/2)}{H\tau/2}\right]^2,\qquad
 H^2=\Lambda/3.
$$
Consequently the relative area deficit is $\Lambda\tau^2/18+O(\tau^4)$. This is a classical result from causal-diamond geometry. It illustrates how fixed clock duration and a measured area could constrain curvature. Using it to assign an area in a specified de Sitter background already presupposes the curvature. The timelike proper clock here is distinct from the preprint's affine null clock. [Gibbons and Solodukhin, *Physics Letters B* 649, 317 (2007)](https://doi.org/10.1016/j.physletb.2007.03.068)

For a homogeneous, spatially flat Friedmann geometry let $a(0)=1$ and $t_\pm=\pm\tau/2$. In conformal time $\xi=\int dt/a(t)$, the waist occurs halfway between $\xi_-$ and $\xi_+$. Expanding the areal radius $a(t_*)(\xi_+-\xi_-)/2$ gives
$$
 \frac{A}{\pi\tau^2}=1-\frac{R\tau^2}{72}+O(\tau^4),
 \qquad R=6(\dot H+2H^2).
$$
The leading deficit measures the Ricci scalar and also responds to matter. The optical focusing of a shear-free radial beam measures $F=R_{ab}k^ak^b$, with its null tangent normalized by $-u\cdot k=1$ at the central epoch. In Einstein gravity with a perfect fluid and a cosmological constant,
$$
 R=4\Lambda+8\pi G(\rho-3p),\qquad F=8\pi G(\rho+p),\qquad
 \Lambda=(R-F)/4+8\pi Gp .
$$
Single-cone Ricci focusing vanishes for any vacuum $\Lambda$. Joint use of both observables separates dust from vacuum under these assumptions and requires knowledge of the fluid pressure in the more general case.

We integrated independent radial null rays for the two halves of each diamond and checked their intersection against conformal quadrature. A separate beam with a past vertex supplies $F$ through its second affine derivative. In matched examples de Sitter with $\Lambda=3$ and dust with $\Lambda=0$ both give $R=12$ in the chosen units. The focused beam gives $F=0$ and $12$ respectively. Radiation gives $R=0$, $F=4$ and $8\pi Gp=1$, recovering $\Lambda=0$ after including the pressure. At four clock durations the de Sitter relative area agrees with the exact result to $6.9\times10^{-15}$. The largest absolute error in the inferred $\Lambda$ across the three models is $1.3\times10^{-6}$ after small-duration extrapolation. These are geometric controls using known input spacetimes. No observational estimate or forecast is inferred.

For an independent quantum prediction, an interacting state selected without a late-time curvature input would have to provide the joint area and clock observable with its physical units and fluctuations. A concrete comparison with the preprint would require the same smearing, polarization, area normalization and generator on each side. A result for that observable at independently fixed inputs could calibrate a model. The published pair amplitude and these classical reconstructions alone supply no map to the GFT coupling. [Replay program](python/null_diamond_calibration.py)
