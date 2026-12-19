# Does a first horizon excursion have a distinct optical signature?

This experiment concerns the spatially flat homogeneous Li–Miao horizon action with a negative additive external vacuum, fixed positive coupling and nonnegative conserved dust. The invariant compared with flat ΛCDM is the distance measured by one observer along a past light ray. The Octic hypothesis is a separate model. The independently measured acceleration scale remains an open target of the research.

## Derivation

Set the present scale factor to one. Use natural units, let $b=\rho_\mathrm{ext}/(3M_P^2)< 0$, $\gamma=c/3>2$, $B_m=\rho_{m0}/(3M_P^2)\ge0$, and let $R_0>0$ be the observer radius. From $\dot\varphi=-1/a$ one obtains $\varphi=R_0+\chi$. Set $y=1+\chi/R_0$, $s=-\log y$ and $q=a y$. The radial equation is

$$q''+3q'+2|b|R_0^2q^3-(\gamma-2)q=B_m R_0^2y^3/2.$$

Radiation cancels from this combination of equations and can still enter through the integration constants. Substitution of $q''+3q'=y^3a_{yy}-2ya$ gives

$$a_{\chi\chi}=B_m/2-2|b|a^3+\gamma a/(\chi+R_0)^2.$$

The second derivative has dimensions of inverse length squared. The identity covers all radial phases on a regular expanding interval. For a homogeneous reference with separately conserved radiation, dust and a positive cosmological constant, $(a_\chi)^2=B+M a+L a^4$ and $a_{\chi\chi}=M/2+2La^3$. An exact common optical profile would therefore require $(\chi+R_0)^{-2}=p/a+h a^2$, with $p=(M-B_m)/(2\gamma)$ and $h=2(L+|b|)/\gamma>0$. Differentiation and squaring remove the unknown radius and yield

$$(B+M a+L a^4)(-p+2h a^3)^2=4a(p+h a^3)^3.$$

Equality on an open interval forces polynomial coefficients to agree. The coefficients of $a^6$ and $a^{10}$ force $B=0$ and $L=h$. The coefficient of $a^7$ then gives $M=4p$, and the coefficient of $a^4$ gives $-27h p^2=0$. Consequently $M=p=0$. The pure de Sitter control is $a=(1+H\chi)^{-1}$, $B_m=0$, $R_0=H^{-1}$ and $(\gamma-2)H^2=2|b|$. A positive constant rescaling of the reference distance rescales $B,M,L$ together and preserves the conclusion. Exact agreement on an interval is stronger than agreement with noisy samples.

## Integral and finite-distance tests

With $K=K'=0$ at the endpoints, subtracting a total derivative gives the weak radial identity. The derivative is that of $Kq'-K'q+3Kq$. In each of the 37 four-bin windows use normalized $t$ and $k=t^2(1-t)^2$, and bracket each moment between monotone adjacent scale factors. Use a common observer, distance scale, dust, and a common magnitude offset across all windows. A witness for these inequalities is weaker than a forward-integrated trajectory. In the finite search $D=B_m/(2H_0^2)$, $P=\gamma/(H_0R_0)^2$, $L_f=2|b|/H_0^2$. The exact inverse optical system is integrated by two distinct methods. Localized searches and boundary optima cannot certify global exclusion.

The absolute-distance test uses the same polynomial kernel in $\chi$. For any monotone interval of width $W$ and range $\Delta a$,
$$|\langle a_{\chi\chi}\rangle_k|\le(10/\sqrt3)\Delta a/W^2.$$
One integration by parts bounds the derivative term by the largest absolute slope of $k$, $1/(3\sqrt3)$, times the total variation, and $\int_0^1k=1/30$. Hence continuity supplies a point in that interval with curvature within the same bound.

Let $K_b=2|b|$, $L_*=\sqrt{\gamma/K_b}$, $\theta=B_m/(2K_b)$ and $a_e=(1+1.6123)^{-1}$. Write $F=a_{\chi\chi}$. The dimensionless residual is
$$F/(K_ba)=\theta/a-a^2+L_*^2/(\chi+R_0)^2.$$
With $W=10^8$ metres, take $\eta=(10/\sqrt3)(\hbar c)^2/(K_b W^2 a_e)$ and $\lambda=\eta/a_e^2$. The function $g(a)=a^2-\theta/a$ is increasing. On a right window with $a\ge a_e$, a curvature sample has $L_*^2/u^2\le g(a_\mathrm{target})+\eta$, where $u=\chi+R_0$ at the sample. Therefore $u_\mathrm{target}\ge f(z)-W$, for the common curve
$$f(z)=L_* (1+z)/\sqrt{1+\lambda-\theta(1+z)^3}.$$
On the left window the analogous lower bound on $L_*^2/u^2$ gives $u_\mathrm{target}\le L_*/\sqrt{g(a_\mathrm{target})-\eta}+W$ whenever the denominator is positive. The right window at the largest high redshift imposes $\theta\le a_h^3+\eta a_h$. Thus on every low point $g-\eta\ge d>0$, with $d=a_l^2-(a_h^3+\eta a_h)/a_l-\eta$. The difference between the two radius functions at a low point is at most $G=L_*(\eta+\lambda)/(2d^{3/2})$, by the derivative bound for $x^{-1/2}$.

For $\theta\ge0$, $f$ is convex on its domain. The observer also has a right window, giving $R_0\ge f(0)-W$. Consequently every interior low/high pair satisfies
$$\chi_l/z_l-\chi_h/z_h\le(2W+G)/z_l.$$
This inequality retains a finite first or final excursion and accounts for the observer boundary. Its conversion to magnitudes requires one absolute lower bound on $\chi_h$ and enough comoving distance at both ends of each chosen window. The endpoint assumptions are part of any stated observational verdict. GW170817 offers an independently measured foreground distance conditional on standard gravitational-wave propagation and corrected recession velocity. Its 68% interval is separate from the Pantheon confidence construction.

## Reproduction and evidence

Use the pinned environment from the preceding research revision and the repository's Mathlib toolchain. The original binned inputs, their revision, and their full systematic covariance are pinned in `inputs/local-horizon-sources.json`. The individual corrected magnitudes and the full covariance at the same release are pinned in `inputs/optical-catalog-sources.json`. The catalogue check uses each source's released CMB-frame and heliocentric redshift and separately reports the two group weightings. The 40-bin file lists the two redshift columns identically. Use the ordinary luminosity-distance relation $d_L=(1+z_\mathrm{hel})\chi(z_\mathrm{cmb})$. The full 40-dimensional 99% Gaussian region uses $\chi^2_{40,0.99}$. A one-dimensional preselected contrast and an optimizer goodness-of-fit statistic have different reference distributions.

From `research/imagined-cosmos/verification` run:

```sh
python python/optical_algebra.py
python python/optical_fit.py
python python/optical_geometry.py
python python/optical_catalog.py
python python/optical_boundary.py
python python/optical_guard.py
python python/optical_coupling.py
(cd lean && lake env bash ../scripts/optical_replay.sh)
```

The magnitude intercept uses the inverse covariance analytically. Proper radial integration, direct optical integration, high-precision endpoint quadrature, sign changes in the kernel and monotone adversarial profiles check different parts of the calculation. Source hashes protect the observations themselves. All Pantheon analyses here reuse an already studied public sample.

## Results and reproducibility

At the supplied electroweak vacuum benchmark, a one-parsec lower bound on the comoving distance to an object below every low-redshift test source suffices. There are two possible placements of the outer boundary. If all high-redshift sources have a full right-hand window, the distance-shape contrast is bounded. If any lacks a window, both outer groups lie in a radial interval of width at most $W$, bounding the outer-minus-guard contrast. The measured values are $0.321880\pm0.034640$ and $0.431331\pm0.084051$ mag with a cross-covariance of $-0.0001967585$ mag$^2$. The model caps are $7.039\times10^{-6}$ and $7.038\times10^{-9}$ mag. The nearest point in the union of the two permitted half-planes has squared Mahalanobis distance 26.335. The boundary of the simultaneous 99% Gaussian region is 9.210. For the chosen width, a foreground distance exceeding $9.529\times10^{11}$ m suffices. The threshold is a sufficient bound. The group selections were developed after earlier analysis of Pantheon. Independent replication requires new supernovae and a frozen selection.

The original 37 window inequalities admit one common nuisance scale of $1.682\times10^{-8}$ m. This is a witness for a necessary condition. Two trajectory integrations at finite search parameters give $\chi^2=72.749$ and $79.516$, while a flat matter-plus-vacuum control gives $\chi^2=39.298$. The separate geometric bound covers the unsearched trajectories. For the 40 published bins, the signal is $0.289755\pm0.029776$ mag and the complete boundary analysis at one parsec excludes the benchmark throughout the simultaneous 99% region. For the catalogue analysis, each source carries its own heliocentric and CMB-frame redshift. The 1048-object input supplies 301 low, 41 high, 13 guard and 13 outer objects. The two reductions use the same sky. Three transposed input covariance pairs differ at the released text precision. Symmetrization preserves the contrast variance, and using either triangle changes the first reported uncertainty by less than $4\times10^{-12}$ mag.

The benchmark supplies the magnitude of the negative vacuum and fixes the coupling from an imposed asymptotic expansion rate. Our exclusion is conditional on these inputs, homogeneous flat geometry, conserved nonnegative dust, monotonicity, ordinary light propagation, standardized luminosities and the published Gaussian covariance. Establishing an independently predicted acceleration scale remains open. GW170817 supplies an independent physical scale at a foreground recession redshift if standard siren propagation and the host velocity correction apply. Its posterior is separate from the supernova covariance.

The weak-equation registration, the absolute-window test and the change to individual redshifts are timestamped. The binned and individual endpoint tests are disclosed as additional follow-ups after earlier projections on Pantheon. Weak identity (private record monorepo#5325 comment 7252447586) · Absolute scale (private record monorepo#5325 comment 7252537355) · Individual observations (private record monorepo#5325 comment 7252595439) · Binned endpoint (private record monorepo#5325 comment 7252722950) · Individual endpoint (private record monorepo#5325 comment 7252748060)

Lean checks the reduction to the optical equation, the weak radial identity, polynomial elimination and its pure de Sitter control, the finite secant and endpoint implications, and the integral curvature bound for a decreasing profile. The physical model assumptions, propagation from the window bound to the observational caps, covariance projection and comparison with the catalogue are stated separately. SymPy checks the polynomial, curvature and window constants. Two independent forms of the ODE, high-precision integration and adversarial monotone curves check the finite computations; the numerical replay records all seven result hashes. The numeric study uses NumPy 2.5.5, SciPy 1.18.1, mpmath 1.3.0 and SymPy 1.14.0. The research Lean toolchain is 4.36.0 with Mathlib revision fc4f59e577feb1a4956671bc04ac18aaaf8cd842.

The original model and its covariant formulation specify the homogeneous background. The Pantheon and GW170817 analyses provide the observations. [Li and Miao, original action](https://arxiv.org/abs/1210.0966) · [Lin, covariant effective field theory](https://doi.org/10.1088/1475-7516/2021/07/003) · [Scolnic et al., Pantheon](https://doi.org/10.3847/1538-4357/aab9bb) · [Abbott et al., GW170817](https://doi.org/10.1038/nature24471)

## Eliminating the positive coupling

The high distance can bound the unknown common length without imposing an asymptotic acceleration. Let $v=1+z$, $D$ be a foreground lower bound and $L_*$ be the common length evaluated in the same distance units. The function multiplying $v$ in $f=L_*v/\sqrt{1+\lambda-\theta v^3}$ is increasing with $v$ and at least $L_*/\sqrt{1+\lambda}$. For every interior low–high pair the lower bound for the high source and upper bound for the low source imply
$$
L_*\,s\le \chi_h-\chi_l+2W,\qquad s=\frac{z_h-z_l}{\sqrt{1+\lambda}}-e,\qquad
e=\frac{\eta+\lambda}{2d^{3/2}} .
$$
Here $d=a_l^2-a_h^3/a_l-\eta(1+a_h/a_l)$, $a_l$ and $a_h$ are taken at the largest selected low and high redshifts, $a_e=1/2.70$, and $\lambda=\eta/a_e^2$. Using the smallest high minus the largest low redshift gives a single lower bound $s$ for every pair. For $d,s>0$, eliminate $L_*$ between this inequality and the original secant defect. With $Q=\max z_h/\min z_l$ and $w=W/D$ one obtains
$$
\frac{\chi_l/z_l}{\chi_h/z_h}\le 1+Q\left[2w+(1+2w)e/s\right].
$$
The pairwise result bounds the equal-weight mean difference of the logarithms. The endpoint branch bounds the outer-minus-guard raw distance ratio by $1+w$. The proof concerns an expanding interval extending through the largest selected redshift with a common observer. The source-level comparison uses redshifts corrected as in the public release.

At $W=10^8$ m, $D=1$ pc and the original electroweak value of $|b|$, the free-coupling caps are $5.39798\times10^{-8}$ and $7.03726\times10^{-9}$ mag. An independent linear program maximizes the distance ratio over the two original linear inequalities in $\chi_l/\chi_h$ and $L_*/\chi_h$. Its optimum lies under the analytic upper bound. Lean checks the minimum secant slope, the radius subtraction and the elimination of the common length. At the preselected width $W=D/1000$, the sufficient threshold in $|b|$ is $1.3483745468\times10^{-36}$ eV$^2$. The threshold is one sufficient boundary under the preselected design. It supplies no evidence that models below it fit.

For the threshold check, both $\eta$ and $\lambda$ are proportional to $1/|b|$. Increasing $\eta$ reduces $d$ and increases $e$, while $\Delta z/\sqrt{1+\lambda}$ decreases. Thus $e/s$ strictly increases throughout the positive-denominator branch. The endpoint cap depends only on $w$. One solver brackets the observed support crossing by varying $\log_{10}|b|$; an independent 70-decimal bisection inverts the monotone function $e\sqrt{1+\lambda}$ directly. Inputs and the unchanged catalogue covariance yield the same two lower supports through a separate projection. Neither the horizon coupling nor an assumed asymptotic expansion rate enters the resulting threshold. The background equation, foreground distance and observational assumptions remain physical inputs. Registered free-coupling test (private record monorepo#5333 comment 7252877003)
