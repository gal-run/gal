# Causal clock response of the neutral six-point interaction

## Result

With a compact SU(2) BF four-simplex vertex, a spin-$1/2$ boundary and a specified stable scalar-clock spectator vacuum, the complete two-vertex projection gives the finite local coefficient $c_6/|g|^2=37/1024$. Sharp and Gaussian clock cutoffs give the same limit. The quadratic spectator vacuum loses stability at finite condensate amplitude. The causal response of the bare Gaussian graph also stays bounded on the history for which its static approximation diverges. The benchmark fixes a conditional local coefficient and exposes a breakdown of the proposed asymptotic use of that coefficient.

## Specified microscopic block

Use the oriented quintic vertex and its conjugate from [the previous matching calculation](GFT-SEXTIC-MATCHING.md). Keep the normalized spin-$1/2$ singlet-pair condensate mode $z$ external and integrate the other modes at quadratic order. The clock $\chi$ has positive kinetic terms $|\partial_\chi z|^2$ and $|\partial_\chi y|^2$. The condensate has the inverted potential $-E^2|z|^2$, with $E^2=3\pi G$ for this normalization. Each spectator has the stable potential $\mu_s^2|y_s|^2$. The benchmark sets $\mu_{1/2}=1$ and $\mu_{3/2}=2$ in clock units, with unit spectator kinetic normalizations. The covariance is diagonal in the ordered spin and intertwiner labels. The interaction potential is $gP+\bar{g}\,\bar{P}$. The gaps specify this action independently of the observed density. Their derivation from a gravitational theory remains open. [Relational-clock action, Oriti et al., Eq. (62)](https://arxiv.org/html/1602.05881)

For the pair of contracted tetrahedra, the shared triangle is the sole free face at each vertex. Tensoring three spin-$1/2$ representations gives two copies of spin $1/2$ and one of spin $3/2$. These are the only spins that can couple with the three fixed faces to a singlet.
There are two intertwiner channels at shared spin $1/2$ and one at $3/2$. The singlet at $1/2$ is the external growing mode, leaving the triplet-pair channel in this partial integration. The three external condensate slots fix the nine unshared faces. The compact geometric face cutoff has no effect once both admitted spins are present. The Lorentzian EPRL vertex also involves auxiliary boost sums. [Lorentzian vertex and its recoupling expansion](https://arxiv.org/abs/1807.03066)

Write the order-$z^3$ quadratic vertex as $z^3y^{\mathsf{T}}By$. With the earlier complementary-pentagon convention and normalized Clebsch–Gordan intertwiners, all ten placements of the mixed face have absolute vertex amplitude $1/8$. The position of that face among the four ordered field arguments labels the four mixed-spin modes. The projected matrices are
$$
B_{1/2}=(1/4),\qquad
B_{3/2}=\frac{1}{16}
\begin{pmatrix}
2&-1&0&0\\
-1&2&0&0\\
0&0&-2&-1\\
0&0&-1&-2
\end{pmatrix}.
$$
Their squared Frobenius norms are $1/16$ and $5/64$. The earlier all-stable example included the condensate singlet in its covariance. This calculation keeps it external. The spin-$1/2$ contractions give zero for a single triplet spectator with four singlets. A mixed-spin spectator cannot occur alone because the shared face touches two tetrahedra.

## Removing the clock cutoff

For gap $\mu_s$, the Euclidean propagator in clock time is $e^{-\mu_s|\tau|}/(2\mu_s)$. The two-line bubble with incoming frequency $\nu$ is
$$
J_s(\nu)=\int_{\mathbb{R}}\frac{dp}{2\pi}
 \frac{1}{[(p+\nu/2)^2+\mu_s^2][(p-\nu/2)^2+\mu_s^2]}
 =\frac{1}{\mu_s(\nu^2+4\mu_s^2)}.
$$
Squaring the time-domain propagator gives the transform. The loop integrand is integrable, and both cutoff multipliers lie between zero and one and converge pointwise to one. Dominated convergence gives the same limit for $|p|\le P$ and for the Gaussian multiplier $\exp[-(p^2+\nu^2/4)/P^2]$. The second cumulant gives the static potential
$$
U_{\mathrm{eff}}(z)=-|g|^2|z|^6\sum_s2\|B_s\|_F^2 J_s(0)
                  =-|g|^2|z|^6\,\frac{37}{1024}.
$$
In the positive-kinetic action convention this potential gives the earlier radial coefficient $c_6=-U_{\mathrm{eff}}/|z|^6>0$. The Lorentzian oscillator energies give an independent sign and normalization check. The growing external coordinate is outside the stationary Gaussian measure.

The numerical replay covers 140 regulated integrals across both gaps, five external frequencies and seven cutoff values. At $P=256$ the maximum relative discrepancy is $4.05\times10^{-7}$ for the sharp cutoff and $1.82\times10^{-4}$ for the Gaussian cutoff. Uncut quadrature agrees with the analytic expression.

## The spectator vacuum has a finite stability interval

Let $\eta=|g||z|^3$ be the mixing amplitude, and let $b$ be a real eigenvalue of $B_s$. A common phase rotation makes the mixing real. At fixed $z$, the complex oscillator splits into two real oscillators with squared frequencies $\mu_s^2\pm 2\eta b$. Its vacuum-energy shift is
$$
\frac{\sqrt{\mu_s^2+2\eta b}+\sqrt{\mu_s^2-2\eta b}}{2}-\mu_s
   =-\frac{b^2}{2\mu_s^3}\eta^2+O(\eta^4).
$$
Summing the shifts reproduces the static coefficient. The spin-$1/2$ block first loses a positive Hessian at $\eta=2$. The mixed block reaches its threshold at $\eta=32/3$. The proposed local constant-curvature branch requires $|z|\to\infty$ at fixed nonzero $g$. Its full history extends beyond the stability domain of this spectator vacuum.

## The retarded response stays bounded on the local test history

After removing the Euclidean cutoff, the stable vacuum gives the analytic retarded response by $\nu^2\mapsto-(\omega+i0)^2$. In clock time the response to $f=z^3$, after extracting $|g|^2$, is
$$
K_R(u)=\theta(u)\sum_s\frac{\|B_s\|_F^2}{\mu_s^2}\sin(2\mu_s u).
$$
The zero-frequency response is $37/1024$, and its nearest pair pole is at $|\omega|=2$. In the local expanding solution, $R'\sim\sqrt{c_6/Z_L}\,R^3$ for $R=|z|$. This gives a finite-clock endpoint $\chi_*$ with $R\propto(\chi_*-\chi)^{-1/2}$. Proper time diverges in the local solution because $\dot\chi\propto R^{-2}$. The local source $f$ nevertheless varies increasingly fast in clock time.

For the corresponding constant-phase test history $f(\chi)=A(\chi_*-\chi)^{-3/2}$ starting at $\chi_0$, write $\delta=\chi_*-\chi$ and $T=\chi_*-\chi_0$. For a finite spectator spectrum, $|K_R(u)|\le u\sum_s2\|B_s\|_F^2/\mu_s$. Thus
$$
|(K_R*f)(\chi)|\le
 |A|\sum_s\frac{2\|B_s\|_F^2}{\mu_s}
 \int_0^{T-\delta}\frac{u\,du}{(\delta+u)^{3/2}}
 \le 2|A|\sqrt{T}\sum_s\frac{2\|B_s\|_F^2}{\mu_s}.
$$
The causal response of the bare Gaussian graph stays bounded, and the static response grows as $\delta^{-3/2}$. In the unit-amplitude test at $T=1/2$ and $\delta=10^{-5}$, the calculated causal-to-static ratio is $2.33\times10^{-7}$. The response test concerns a specified history in the order-$|g|^2$ kernel. The full strong-amplitude evolution would require an interacting state and a causal calculation about that state.

The geometric part here is compact BF and the scalar-clock evolution is Lorentzian. The physical four-dimensional Lorentzian EPRL interaction, the state-dependent matching, the higher orders and an observationally calibrated $G\Lambda$ remain open.

## Reproduce

From the verification directory, run the following with SciPy and SymPy.

    python python/gft_six_point_clock.py

The program contracts the ten mixed-spin placements, verifies the two regulator sequences, derives the vacuum-energy coefficient symbolically, and tests the retarded transform and clock history numerically. [Measured JSON](results/gft-six-point-clock.json)
