# High-spin volume and the limits of the free energy bound

## Volume can outrun the mean free energy

The preceding finite-mode argument relies on a bound for volume per unit free energy. We test whether that bound is uniform in the spin cutoff. The compact control uses the exact four-valent equal-spin tetrahedron matrix of [Bianchi and Haggard, *Physical Review D* 86, 124010 (2012)](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.86.124010), in units where volume is the square root of the absolute oriented triple product. The Lorentzian control uses the spacelike, monochromatic large-$\rho$ volume scaling of [Jercher, Oriti and Pithis, *JCAP* 01, 050 (2022), Eqs. (2.25)–(2.26)](https://doi.org/10.1088/1475-7516/2022/01/050). The latter is a reduced model. That paper identifies the diagonalization for general labels as an open problem. The Casimir in [Dekhil, Jercher and Pithis, *Physical Review D* 111, 026014 (2025), Appendix A](https://journals.aps.org/prd/abstract/10.1103/PhysRevD.111.026014) motivates a test with $\omega(\rho)=\sqrt{1+\rho^2}$ and $v(\rho)=\omega^{3/2}$. The spin-dependent kinetic weights in their Eq. (16) permit other choices. The calculation fixes dimensionless units throughout.

For four equal compact spins write $L=2j+1$. The oriented-volume matrix has $L-1$ nearest-neighbour links
$$
 b_k=\frac{k^2(L^2-k^2)}{8\sqrt{k^2-1/4}},\qquad 1\le k< L .
$$
A diagonal change of phase gives a real symmetric tridiagonal matrix with entries $b_k$. Its largest eigenvalue is at most $2\max_k b_k\le L^3/9$. On dividing by $L^3$, the link profile converges to $x(1-x^2)/8$, with a maximum at $x=1/\sqrt3$. A normalized vector constant on $\lfloor\sqrt L\rfloor$ adjacent entries near this maximum gives the same limiting eigenvalue $1/(6\sqrt3)$ by the Rayleigh quotient. Thus $v_{\max}\sim L^{3/2}/\sqrt{6\sqrt3}$ while the free benchmark frequency at zero rod momentum is $L$. A separate computation of the magnetic singlet controls the link formula through $j=3/2$.

In the Lorentzian control, use normalized, disjoint radial shells at finite label and at $\rho\sim R$, with the corresponding normalized Plancherel wave packets. A superposition with high-shell probability $p_R=({E-\omega_{\rm low}})/({\omega_R-\omega_{\rm low}})$ holds the mean free energy at $E$. Since $p_R\asymp R^{-1}$, its mean volume grows as $R^{1/2}$ and its relative standard deviation grows as $R^{1/2}$. The same distinction appears for an individual normalized radial probability density proportional to $\rho^{-9/4}d\rho$ at $\rho\ge1$. Its first energy moment converges, while the mean volume truncated at $K$ grows as $K^{1/4}$. Here the specified radial density includes the measure. The replay measures logarithmic slopes $0.486$ for the shell mean, $0.514$ for its relative standard deviation and $0.256$ for the truncated tail mean. [Numerical evidence](results/gft-continuum-volume.json)

## A cutoff-independent bound for states with bounded fluctuations

Let $H_0=d\Gamma(\omega)$ and $V=d\Gamma(v)$ be commuting nonnegative free operators and suppose $\omega\ge c v^{2/3}$ for a fixed $c>0$. The concavity inequality $\sum_i v_i^{2/3}\ge(\sum_i v_i)^{2/3}$ gives $H_0\ge cV^{2/3}$ on every occupation configuration and hence as a quadratic-form inequality. With $\bar V=\langle V\rangle>0$, $E_0=\langle H_0\rangle$, and $\delta=\Delta V/\bar V$, Hölder interpolation gives
$$
 \bar V \le \langle V^{2/3}\rangle^{3/4}\langle V^2\rangle^{1/4},
 \qquad
 \bar V\le (E_0/c)^{3/2}\sqrt{1+\delta^2}.
$$
The interpolation is sharp for a probability distribution supported on zero and a single positive volume. A finite free-energy moment $\langle H_0^{3/2}\rangle$ gives a first-volume-moment bound directly. The fluctuation bound also applies to an interacting theory if a regulator-independent inequality $H\ge aH_0-B$ with $a>0$ has been proved. The odd quintic potential alone does not give such a bound. In the diagonal free examples $[H_0,V]=0$ and a volume selected at preparation stays fixed.

## Spatial scalar rods and stable projection

The signed kernel in [Gielen and Mickel, *Classical and Quantum Gravity* 41, 165002 (2024), Eqs. (9)–(18)](https://doi.org/10.1088/1361-6382/ad5bb6) allows a distinct free benchmark. In a $2\pi$ rod box, a compact equal-spin choice gives $\omega^2=L^2+1-|\mathbf k|^2$. Taking $\mathbf k=(L,0,0)$ keeps $\omega=1$ as $L\to\infty$, and a volume eigenmode has exactly zero fluctuation of the integrated volume. At fixed spin the same kernel also contains inverted modes of rate $\kappa_{\mathbf k}=\sqrt{|\mathbf k|^2-L^2-1}$. At a nonzero relational time $\chi$ their vacuum-mixing coefficient satisfies $|\beta_{\mathbf k}|\ge|\sinh(\kappa_{\mathbf k}\chi)|$ for any positive diagonal oscillator reference frequency. The sum of $|\beta_{\mathbf k}|^2$ diverges, violating the usual Fock implementability condition. The exponentially expanded one-mode eigenvectors also make the classical symplectic map unbounded in any fixed one-particle norm containing each such finite mode. This argument concerns the regular Fock representation. [Shale, *Transactions of the AMS* 103, 149–167 (1962)](https://doi.org/10.1090/S0002-9947-1962-0137504-6)

Projecting onto stable modes does not in general preserve the unprojected dynamics. In a two-sector local rod benchmark with $\Omega^2=M^2-k^2$ and $M^2=k^2+1$ at the seed, take a timelike seed $b=B\cos(kx)\cos\chi$. The mixed quintic term gives a spacelike source $g b^4$. Its $4k$ coefficient is $gB^4\cos^4\chi/16$ with inverted rate $\gamma=\sqrt{15k^2-1}$. At first order in $g$, the zero-initial-data driven response is
$$
 \frac{gB^4}{16}\int_0^\chi
 \frac{\sinh(\gamma(\chi-s))}{\gamma}\cos^4 s\,ds .
$$
For fixed $0< \chi< \pi/4$ it grows as $e^{\gamma\chi}/\gamma^2$ as $\gamma$ increases. Across seed wavenumbers $4$ to $256$, the first-order time to reach one tenth of the seed falls from $0.619$ to $0.0180$. The nonlinear Galerkin replay exercises the source over short evolution intervals and three harmonic cutoffs. Energy drift stays below $9\times10^{-17}$ in the tested dimensionless equations. These results establish leakage for this real local benchmark, without assuming that an exact tensor vertex yields the same nonlinear time scale. [Leakage replay](results/gft-stable-sector-leak.json)

Adding $+\ell^2|\mathbf k|^4$ gives a controlled free comparison. With a fixed positive $\ell$, the minimum frequency grows at large spin. With $\ell_L=1/(2L)$ and $M^2=L^2+1$, the dispersion is $1+(|\mathbf k|^2-2L^2)^2/(4L^2)$, so $(L,L,0)$ is an exact unit-frequency mode for every $L$. This stable benchmark still contains infinitely many orthogonal unit-frequency modes even in a fixed rod box. It has infinite one-particle heat trace at every positive inverse temperature. In the corresponding continuous benchmark, a fixed one-percent perturbation of the tuned coefficient's length restores a growing gap or yields an instability at large label. The stable soft modes establish kinematic freedom to store volume. They supply no dynamics that populate successively larger volume while retaining small fluctuations.
