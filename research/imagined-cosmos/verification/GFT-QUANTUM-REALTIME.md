# Quantum evolution through the Gaussian instability

## Abstract

We evolve a non-Gaussian state in the homogeneous two-mode Barrett–Crane projection through the loss of positive Gaussian stiffness. Two self-adjoint Hamiltonians agree exactly on a neighborhood containing the crossing. They give closely agreeing quantum trajectories just beyond it and different later proper-time volumes. A conserved-energy bound excludes indefinitely sustained expansion with positive acceleration for any potential bounded below in the canonical clock model. An exactly solvable attractive quintic ray exhibits a separate obstruction to removing the outer boundary. With the local operator fixed, its two self-adjoint boundary conditions give different spectra and limiting Weyl functions. The two calculations separate real-time evolution through the crossing from the additional microscopic data needed to predict a unique late-time history.

## Two-mode quantum Hamiltonian

Take one real mode in each of the spacelike and timelike sectors of the $(4,1)$ and $(3,2)$ Barrett–Crane action [1]. Write their amplitudes as $a,b$. Use canonical scalar-clock evolution with the stipulated dimensionless Hamiltonian

$$
\mathcal H_m=\frac{p_a^2+p_b^2}{2}
+\frac{a^2+2 b^2}{2}
-f_m(R)\big(gab^4+hb^5\big),\qquad R=\sqrt{a^2+b^2}.
$$

Here $f_m(R)=1$ for $R\le R_m$, decreases smoothly over width $0.32$, and vanishes beyond that interval. In the transition its value is $1-10s^3+15s^4-6s^5$, where $s=(R-R_m)/0.32$. Thus the difference between the two interactions is supported strictly outside the common matching region. The taper replaces the unstable large-amplitude potential by a confining completion. It is an input to this benchmark. The Lorentzian spin-foam action supplies no value for it in this projection.

Use $g=h=1$, $\hbar=0.04$, and an initially Gaussian packet centered at $(0.25,0.31)$ with independent position standard deviations $0.09$ and mean momenta $(0.35,0.83)$. These dimensionless inputs contain no dark-energy data. The two matching radii are $1.18$ and $1.53$. The positive kinetic terms and bounded interaction perturbation give a uniquely self-adjoint generator for each fixed taper. We use $V=v\langle a^2\rangle$ and proper time $dt/d\chi=V/\pi_\chi$, with $v=\pi_\chi=1$ in the replay. This choice implements a volume observable motivated by the spacelike sector and the canonical scalar-clock map used in the earlier analysis. It does not incorporate all relational observables of the continuum theory.

The Schrödinger state is evolved in scalar-clock time with the full coupled Hamiltonian on a sequence of Fourier grids. The proper-time rate is $H=\pi_\chi V'/(3V^2)$. Its numerator is evaluated from the quantum current, $V'=2v\,{\rm Re}\,\langle a\psi,p_a\psi\rangle$. Probability mass near the position edge and momentum cutoff is checked separately. The Gaussian boundary diagnostic is the lowest eigenvalue of the untapered potential Hessian at the instantaneous packet center. The Hessian is positive at the initial center and becomes indefinite. The timelike marginal's excess kurtosis measures departure from a Gaussian state independently of that Hessian diagnostic.

## Shared evolution and distinct proper-time histories

The first sampled negative Hessian eigenvalue occurs at clock time 0.135 in both completions. At clock time 0.375, the timelike marginal has excess kurtosis 0.155 and 0.157, while the expected volumes differ by only 2.5e-07.

![Expected volume in proper time for the two completions, and timelike excess kurtosis immediately across the Gaussian crossing.](../whitepaper/figures/quantum-real-time.png)

**Figure 1.** Both evolutions start from the same state and have identical local interactions through the matching region. A dotted line on the right marks the first sampled Gaussian crossing. The proper-time volumes on the left diverge at later times. All quantities are in the dimensionless benchmark units.

For any two such completions and the same initial state, Duhamel's formula bounds the norm difference of their evolved states by the time integral of $\lVert(U_1-U_2)\psi_2\rVert/\hbar$. Here $U_j$ denotes the potential for completion $j$. The integrand is supported outside their common interior. The measured quadrature of this integral at the early non-Gaussian sample is 0.0104. This number is an estimate of the bound from the sampled histories. The volume difference computed from the two trajectories is independently small there.

On a common proper-time interval, the maximum volume separation rises to 0.05554. The second momentum preparation gives a separation of 0.05212. The last spatial and temporal refinement changes the volume at matched clock time by at most 1.9e-07, and enlarging the box at the same spacing changes it by 1.8e-13. Across both finest trajectories the largest energy drift is 1.3e-05, and the largest probability near the Fourier edge is 1e-11.

This comparison establishes sensitivity to the large-amplitude completion at late times in the two-mode benchmark. It also verifies an interval of propagation beyond the Gaussian instability. The calculation uses two distinct potentials rather than two numerical discretizations of the same potential. A separate comparison at fixed potential and successive refinements supplies the numerical error scale.

## Uniform volume bound at fixed completion

For each fixed $R_m$, its potential obeys $U_m\ge (a^2+2b^2)/2-C_m$, where $C_m=(|g|+|h|)(R_m+0.32)^5$ is one explicit bound. The conserved energy $E=\langle\mathcal H_m\rangle$ implies

$$
\frac{\hbar^2}{8(E+C_m)}
\le \langle a^2\rangle \le 2(E+C_m).
$$

The upper bound is the positive quadratic term in the Hamiltonian form. For the lower bound use $\langle a^2\rangle\langle p_a^2\rangle\ge\hbar^2/4$ and $\langle p_a^2\rangle\le2(E+C_m)$. Thus proper time extends indefinitely with the clock and the spatial volume stays bounded above and away from zero at finite energy. Its time-averaged Hubble rate,

$$
\frac{1}{T}\int_0^T H\,dt=\frac{\log V(T)-\log V(0)}{3T},
$$

tends to zero. This rules out a positive late-time limit for $H$ in any fixed confining completion in the class. The bounds depend on $R_m$.

### General growth bound for lower-bounded potentials

The exclusion of sustained acceleration extends beyond confining potentials. Let $U\ge-C$ in any time-independent canonical two-mode Hamiltonian with positive kinetic terms $(p_a^2+p_b^2)/2$. On every finite-energy trajectory, $\langle p_a^2\rangle\le 2(E+C)$. For $X(\chi)=\sqrt{v\langle a^2\rangle}$, the quantum current and Cauchy–Schwarz give

$$
\left|\frac{dX}{d\chi}\right|\le \sqrt{v\langle p_a^2\rangle}\le \sqrt{2v(E+C)}.
$$

This bound also holds in the finite-energy form domain. Apply the current identity first to the bounded multiplication operators $a_M=M a/\sqrt{M^2+a^2}$, which have derivative bounded by one. The square roots of their second moments satisfy the same bound. Monotone convergence as $M\to\infty$ yields it for $a$, starting from a finite initial volume. The uncertainty inequality gives a positive lower bound on $V=X^2$ for the same finite-energy trajectory. Thus the clock map extends to infinite proper time.

Since $dt/d\chi=X^2/\pi_\chi$, the proper-time derivative of $X^3=V^{3/2}$ obeys

$$
\left|\frac{d}{dt} V^{3/2}\right|
\le 3|\pi_\chi|\sqrt{2v(E+C)} .
$$

Consequently a scale factor proportional to $V^{1/3}$ grows at most as $O(t^{2/9})$. An expanding scale factor with nonnegative acceleration for all sufficiently late times would grow at least linearly. The two statements are incompatible. The free one-mode case gives the sharp exponent: the second moment grows as $\chi^2$, proper time as $\chi^3$, and the scale factor as $t^{2/9}$. Thus boundedness of the potential below already excludes indefinitely sustained acceleration in the stated canonical clock dictionary, even when the potential does not confine the volume. For any finite set of canonical modes with unit positive kinetic normalization and a nonzero positive-semidefinite quadratic volume matrix $W$, replace $a$ by $W^{1/2}q$. The bound on $d\sqrt V/d\chi$ gains at most a factor $\sqrt{\|W\|}$. The uncertainty bound in any direction with nonzero volume weight gives the same proper-time conclusion. The growth exponent is unchanged. A surviving theory needs a way beyond these hypotheses, such as a different physical volume or clock map or a controlled interacting limit whose conserved energy does not bound the required kinetic moment.

## Removing a large-amplitude boundary on the attractive quintic ray

A separate exact control isolates the boundary question without a two-dimensional grid. With $h=0$ and no quadratic terms, the classical mixed ray $b=2a$ of the homogeneous equations has an attractive quintic radial potential. We canonically quantize its outward half-line by itself, with a Dirichlet condition at $r=0$, and rescale units to write

$$
L=-\frac{d^2}{dr^2}-r^5,\qquad r>0.
$$

This is a quantization of the restricted radial benchmark. It does not assert that the transverse quantum motion in the two-dimensional problem can be omitted.

The two real zero-energy solutions are multiples of $\sqrt r\,J_{\pm1/7}(2r^{7/2}/7)$. Denote them $u_+,u_-$ and normalize at the origin by $(u_+,u_+')=(0,1)$ and $(u_-,u_-')=(1,0)$. Both decay in envelope as $r^{-5/4}$. The endpoint at infinity is therefore limit-circle in the Weyl classification [2]. The differential expression and the origin condition permit a family of self-adjoint realizations parametrized by one more boundary condition at infinity. For example, imposing vanishing limiting Wronskian against $u_+$ includes $u_+$ as a zero-energy eigenstate. Imposing the corresponding condition against $u_-$ excludes it since the Wronskian of the two functions is $-1$. No change in the local Hamiltonian or origin condition is involved.

For a numerical control use a Dirichlet wall at successive zeros of $u_+$ or $u_-$. At spectral parameter $z=i$, write the two solutions with the above initial data in that energy-zero basis with coefficient matrix $C(r)$. Its derivative is obtained by variation of parameters. Its coefficients are proportional to products $u_j u_k$ and are integrable at infinity, so $C(r)$ converges and $\det C(r)=1$. At a zero of $u_+$ the logarithmic derivative at the origin of the right solution normalized to value one, $m(z)$, is $-C_{--}/C_{-+}$. At a zero of $u_-$ it is $-C_{+-}/C_{++}$. The two limits are distinct from the unit determinant. Their denominators are nonzero at $i$, since a self-adjoint realization has no eigenvalue at a non-real parameter. This gives two wall-removal sequences selecting different resolvents.

In the two wall sequences extended to radius about 11, the measured separation in $m(i)$ is 0.41996. The last within-sequence differences are at most 0.0044. The largest transfer determinant residual is 2.2e-11.

The boundary result is exact in the radial control only. It identifies how identical local quintic data can permit different quantum evolutions even as a wall goes to infinity. It provides a reason to demand a physical domain and state for an independently normalized prediction by the continuum theory.

## Reproduction and implications

~~~sh
python verification/python/gft_bc_realtime.py /tmp/gft-bc-realtime.json
python verification/python/gft_quintic_boundary.py /tmp/gft-quintic-boundary.json
~~~

The quantum evolution through the Gaussian threshold is possible in the tested finite-mode system. Canonical completions with a lower-bounded potential cannot sustain acceleration in this clock map, and the exact radial control allows inequivalent boundary choices. A viable route needs a Lorentzian domain and independently normalized state for which the volume can grow without violating the conserved-energy bound, followed by a controlled continuum and observational test. This mathematical study supplies no survey detection or fit. External reproduction remains open.

[Two-mode trajectories](results/gft-bc-realtime.json) · [Radial boundary controls](results/gft-quintic-boundary.json)

## References

1. R. Dekhil, A. F. Jercher and A. G. A. Pithis, *Phase transitions in TGFT: Landau–Ginzburg analysis of the causally complete Lorentzian Barrett–Crane model*, Section 4.1. [arXiv:2407.02325](https://arxiv.org/html/2407.02325#S4.SS1)
2. D. R. Yafaev, *Semiclassical analysis in the limit circle case*. [arXiv:2106.04196](https://arxiv.org/abs/2106.04196)
3. [Coupled Lorentzian condensates and the limit of the one-loop acceleration mechanism](GFT-COUPLED-DYNAMICS.md), Imagined Cosmos.
