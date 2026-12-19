# Homogeneous stability, vacuum response and clocks between horizons

An exact equilibrium can accelerate and still fail the physical test when perturbed. We derived a vacuum response inequality for any finite number of scalar fields in a four-dimensional scalar–tensor–Gauss–Bonnet action. We then tested the stationary equations, constrained evolution and a published long-lived exception independently. A second result bounds the reading of a physically normalized clock throughout a black-hole–de Sitter static patch. The bounds and the scale-setting example change the mathematical claims our paper can defend.

## Stationary response to a matter vacuum shift

Use a fixed Jordan matter frame with fixed microscopic couplings, positive $F$, a positive field-space kinetic metric $G$, and action
$$
S=\int \sqrt{-g}\,[ F(\phi) R/2-\tfrac12G_{ij}(\phi)\partial\phi^i\partial\phi^j
                     -U(\phi)-\rho+f(\phi)\mathcal G]\,d^4x .
$$
The additive matter vacuum $\rho$ is varied independently. On a constant-field expanding de Sitter branch $R_{\mu\nu}=\Lambda g_{\mu\nu}$, $H^2=\Lambda/3>0$. The Euler density is $8\Lambda^2/3$. Its constant coefficient makes no local contribution to the four-dimensional metric equation. The independent stationary equations are $F\Lambda=\rho+U$ and $U_i=2\Lambda F_i+(8/3)\Lambda^2 f_i$. All derivatives below are evaluated at an equilibrium in local normal field coordinates.

Let $D_{ij}=U_{ij}-2\Lambda F_{ij}-(8/3)\Lambda^2 f_{ij}$, $q_i=F_i+(8/3)\Lambda f_i$, $v=d\phi/d\rho$ and $\chi=d\Lambda/d\rho$. Differentiation gives $F\chi=1+\Lambda q\cdot v$ and $Dv=2q\chi$. Independently eliminate the metric perturbation. The homogeneous Friedmann constraint is
$$
3FH^2=\rho+U+\tfrac12 G_{ij}\dot\phi^i\dot\phi^j-3H\dot F-24 H^3\dot f.
$$
For perturbations $x$ the lapse-fixed physical Hubble perturbation is $\delta H=q\cdot(Hx-\dot x)/(2F)$. Substituting in the field equations gives
$$
Z(\ddot x+3H\dot x)+Kx=0,\qquad
 Z=G+3qq^T/(2F),\quad K=D-2\Lambda qq^T/F .
$$
Consequently $Kv=2q/F$ and
$$
\boxed{F\chi=1+\tfrac12\Lambda F\, v^TKv .}
$$
The generalized homogeneous mass matrix has nonnegative eigenvalues only if $K$ is positive semidefinite, since $Z$ is positive definite. Every differentiable branch with this necessary stability property therefore satisfies $F\chi\ge1$. This also covers differentiable directions at semidefinite points. At a fold the derivative itself may fail to exist. A branch with $F\chi< 1$ has a negative homogeneous direction. Two genuinely stable models may still make different absolute predictions for the same vacuum input. A stationary mechanism in this class cannot render its prediction insensitive to an arbitrary added matter vacuum. With constant $F$, the mean value theorem gives $F(\Lambda_2-\Lambda_1)\ge\rho_2-\rho_1$ on a continuous branch satisfying the differentiable bound between the endpoints. When $F$ varies, the Einstein comparison is its instantaneous frozen-field value. Fifth forces and local screening affect a translation to a Cavendish measurement. A freely falling array reads an isotropic change in relative acceleration $\delta\Lambda\,\ell/3$ in natural units.

A growing mode can be too slow to observe. Define $S=F\chi$ and $\beta_v^2=3(q\cdot v)^2/(2F\,v^T Z v)$. The Rayleigh quotient of the branch tangent in Hubble units obeys
$$
\frac{v^TKv}{H^2 v^TZv}(S-1)=4\beta_v^2.
$$
For $S< 1$ at least one mode grows at $s/H\ge(\sqrt{9+16\beta_v^2/(1-S)}-3)/2$. The relation is exact for a single field. Inferring an observational exclusion requires an independent mixing or lifetime bound, an initial displacement, and a finite history. The matrix result follows from the action in this note. Lean checks the differentiated constraints, elimination identities, quadratic-form inequality, finite-shift corollary and characteristic relation. The covariant variational equations and generalized spectral decomposition are supplied as mathematical physics inputs. This scope avoids claiming a formalization of all of general relativity.

A numerical control solves shifted nonlinear stationary equations and, separately, finite-differences the constrained time-evolution vector field. The deterministic suite contains 150 actions with one, two, three, four and six fields. All 56 equilibria classified as stable have $1.01150\le S\le62.5739$. Of 94 unstable examples, 80 have $S< 1$. The maximum relative finite-difference error (scaled by the larger of unity and the susceptibility magnitude) is $6.7\times10^{-6}$; the maximum absolute discrepancy between dynamical Jacobian entries is $5.1\times10^{-10}$. All 150 cases and tangent growth-rate checks are retained in the result. This is a cross-check of a theorem and carries no cosmological likelihood. Published effective-potential stability and long-lived low-curvature saddles are close precedents. The originality of the response identity has not been established by independent review. [Pozdeeva et al.](https://doi.org/10.1103/PhysRevD.100.083527) · [Batra et al.](https://doi.org/10.1103/PhysRevD.78.043507)

## A scale-setting equation tested at zero input

Use $f=\eta\phi^2/2$, $U=m^2\phi^2/2+\lambda\phi^4/4$, constant $F=M_{\rm Pl}^2$, $\eta,\lambda>0$, $m^2\ge0$. For $\phi\ne0$, the stationary scalar condition is $\lambda\phi^2=(8/3)\eta\Lambda^2-m^2$. Eliminating $\phi$ yields
$$
 \rho=F\Lambda-\frac{16\eta^2}{9\lambda}\Lambda^4+\frac{m^4}{4\lambda}.
$$
The field restoring coefficient is $K=2\lambda\phi^2[1-64\eta^2\Lambda^3/(9\lambda F)]$, with kinetic coefficient $1+96H^4(\eta\phi)^2/F$. At $\rho=0$ any positive root on the nonzero-field branch satisfies $16\eta^2\Lambda^4/(9\lambda)=F\Lambda+m^4/(4\lambda)$. The bracket is at most $-3$. A homogeneous perturbation therefore grows. The trivial-field branch at zero offset has $\Lambda=0$.

| Vacuum offset | Curvature | Frozen-field-normalized response | Largest homogeneous exponent in Hubble units |
|---:|---:|---:|---:|
| 0 | 0.826313 | −0.3320 | +0.7430 |
| 0.30 | 0.315004 | +1.2858 | −1.0836 |
| 0.30 | 0.681916 | −0.7969 | +0.5351 |

The parameters are $F=\eta=\lambda=1,\ m^2=0.1$ in internal units. Initial perturbed solutions satisfy the exact Friedmann constraint. Integrating the time derivative of that constraint with the unexpanded scalar equation reproduces all three stability signs. The growing zero-offset solution is a constructive counterexample to an existence-only discovery criterion. No observed cosmological scale was used.

The low-curvature solution of Batra, Hinterbichler, Hui and Kabat is an external test. In our sign convention $U=-J\phi,\ f=-\eta\phi^2/2,\ F=1$, it obeys $\Lambda^2(\rho-\Lambda)=3J^2/(8\eta)$. Differentiation yields $S=\Lambda/(3\Lambda-2\rho)$. At $\rho=1,\Lambda=0.01$ we obtain $S=-0.00507614$. Holding $J^2/\eta$ fixed permits e-folding times of 1.205, 1,905 or 19.0 million Hubble times as $\eta$ takes values $1,10^{-4},10^{-8}$. These are illustrative parameter comparisons. The paper's Appendix C explicitly identifies the instability timescale. A slowly growing mode is a genuine escape from an infinite-time attractor requirement at the age of observation. Time-dependent Horndeski adjustment is another distinct possibility. [Low-curvature construction](https://doi.org/10.1103/PhysRevD.78.043507) · [Time-dependent de Sitter adjustment](https://doi.org/10.1103/PhysRevD.91.084029)

## A finite vacuum transition separates persistence from adjustment

Starting exactly at the published low-curvature saddle is favorable to the proposed mechanism. Compare two otherwise identical universes. At one event decrease the matter vacuum by $\Delta>0$ in one and put the same amount into positive radiation. The initial total energy, Hubble rate, field and velocity match across the event. Radiation subsequently redshifts as $\Delta a^{-4}$. The model parameters are identical in the two universes. Dynamical time is the proper time of comoving observers. A fractional change in their geodesic acceleration means the change in $3(\dot H+H^2)$ divided by the change in GR with the same initial geometry and source. Both changes are evaluated at equal $a$.

In units $F=1$, solve the Raychaudhuri and scalar equations together for $\dot H,\ddot\phi$. With $g=f_{,\phi}$, the two rows of the coefficient matrix are $(2+16Hg\dot\phi,\ 8H^2g)$ and $(-24H^2g,\ 1)$. Their sources are $-\dot\phi^2-4\rho_r/3+8H^3g\dot\phi-8H^2 f_{,\phi\phi}\dot\phi^2$ and $-3H\dot\phi+J+24gH^4$. We monitored the original undifferentiated Friedmann constraint and repeated all 15 histories using an explicit high-order integrator and an implicit collocation integrator. The initial dimensionless vacuum density is 1, the low curvature is 0.01 and $3J^2/(8\eta)$ is fixed as the coupling is varied between models.

| Low-branch coupling $\eta$ | Shift in units of initial curvature density | Acceleration response / GR after one e-fold | After three |
|---:|---:|---:|---:|
| $10^{-8}$ | 0.10 | 1.00000002 | 1.00000 |
| $10^{-4}$ | 0.10 | 1.00016 | 1.00129 |
| 1 | 0.10 | 0.48332 | 10.4963 |

The last trajectory approached a singular acceleration matrix after 3.238 initial Hubble times. We report the event where its determinant was $10^{-4}$ of its initial value. A second threshold of $10^{-3}$ tests the stopping-time dependence; the evolution beyond this boundary is unresolved. The weakly mixed saddle persists for millions of Hubble times if left undisturbed. Immediately after a conserved finite change, its response instead approaches that of a frozen scalar. The stationary low-curvature susceptibility $-0.005076$ cannot be substituted into this finite-time experiment.

A release twice the initial effective curvature density produces turnaround after $0.392699079$ initial Hubble times for the weakly mixed low branch. The independent weak-interaction limit supplies a clock prediction: $y=a^2=\cos(2H_0 t)+\sin(2H_0 t)$ with turnaround at $H_0t=\pi/8=0.392699082$. The analytic Friedmann first integral and the endpoint trigonometric identity are checked in Lean. This result specifies an initial condition and a source. It places no limit on arbitrary phase-transition histories or unrelated rolling theories. [The microscopic model](https://doi.org/10.1103/PhysRevD.78.043507)

## A freely falling clock between two future horizons

Work to leading test-field order in Schwarzschild–de Sitter. At fixed potential slope $V'$ solve $(r^2 f_{\rm met}\psi')'=V'r^2$ with $\phi=\mu t+\psi(r)$. Future regularity fixes $r^2 f_{\rm met}\psi'=\mu r_b^2$ at the black-hole horizon and $-\mu r_c^2$ at the cosmological horizon. It follows that $\mu=-V'(r_c^3-r_b^3)/[3(r_b^2+r_c^2)]$. A source-free scalar has zero constant drift when both future horizons are required to be regular. This two-horizon slow-roll balance is known. [Gregory et al.](https://doi.org/10.1007/JHEP10%282017%29118)

The geodesic at rest between these horizons is at $r_0^3=3M/\Lambda$. Its proper drift is $\mu/\sqrt{f_{\rm met}(r_0)}$. Define $x=r_b/r_c,\ D=1+x+x^2,\ V=3[x(1+x)/2]^{2/3}$ and $Z=(1+x^2)(1+2x)(2+x)$; $V$ here denotes a dimensionless radius combination. The squared normalized clock reading is $N/(3Z^2)$, with $N=4D^2(D^2+DV+V^2)$. Rationalizing the lapse removes the removable zero at coalescence. The discriminant $4D^3-27x^2(1+x)^2=(1-x)^2(1+2x)^2(2+x)^2$ implies $3x\le V\le D$. For the upper bound, $Z-2D^2=x(1-x)^2\ge0$. For the lower bound, $N(x,3x)-Z^2=x(8x^6+71x^5+148x^4+194x^3+148x^2+71x+8)\ge0$. The sharp result and inverse test are
$$
 \frac{1}{\sqrt3}\le\frac{\sqrt{\Lambda}\,|\dot\phi_{\rm clock}|}{|V'|}\le1,\qquad
 \frac{V'^2}{3\dot\phi_{\rm clock}^2}\le\Lambda\le\frac{V'^2}{\dot\phi_{\rm clock}^2}.
$$
An independent ODE check in the product Nariai geometry gives $\dot\phi=-V'/\sqrt{\Lambda}$. The curvature-coupled field has a distinct linear response, since its Euler invariant is three times higher in Nariai than de Sitter at the same $\Lambda$. A threshold $8\eta\Lambda^2/3< m^2< 8\eta\Lambda^2$ makes the throat unstable with a stable homogeneous four-dimensional vacuum. The threshold requires independent particle mass and coupling inputs. It does not select the absolute vacuum offset. [Curvature-induced scalarization](https://doi.org/10.1103/PhysRevLett.120.131104)

## Which black-hole mass grows?

A spherical generalized Vaidya computation constructs the complete Einstein tensor and angular Weyl curvature from the metric. In geometric units the invariant spherical mass is $m=M(v)+\Lambda r^3/6$, whereas the Weyl mass is $M(v)$. Comoving boundary volume can grow as $a^3$ with fixed orbital mass. Radial flux for this metric contracted with a timelike boundary velocity and normal is $M'(v)(dv/d\tau)^2/(4\pi r^2)$. Smooth matching to a comoving perfect fluid, with no surface stress, then requires constant $M$. Noncomoving flux, shells and different matter stress change the conditions. For a static isotropic timelike layer supporting a de Sitter core, the negative core Komar mass plus the layer mass equals the positive exterior mass. The dominant energy bound $2M/R\le24/25$ is sharp and known. These static objects are horizonless. [Invariant mass analysis](https://doi.org/10.1088/1475-7516/2024/03/026) · [Thin-shell energy conditions](https://doi.org/10.1088/0264-9381/24/22/022)

For actual horizons the regular Schwarzschild solution in advanced coordinates is $\phi=\mu[v-r-2M\ln(r/2M)]$. Integrating its radial energy flux gives $\dot M=16\pi G^2M^2\dot\phi_\infty^2$ for a canonical field with $c=1$. Its cosmological fractional growth is $k_{\rm abs}=6(GMH/c^3)\Omega_\phi(1+w_\phi)$, to leading order in scale separation. At a benchmark $w_\phi=-0.95,\Omega_\phi=0.7,H_0=67.4$ km/s/Mpc, $k_{\rm abs}=7.388\times10^{-23}$ for Gaia BH3 and $1.469\times10^{-14}$ for $6.5\times10^9$ solar masses. Reaching three by extrapolation would require a Schwarzschild radius 28.6 Hubble radii, outside the local approximation. For an axisymmetric homogeneous distant drift, the subextremal Kerr answer at fixed mass is multiplied by $(1+\sqrt{1-\chi_{\rm spin}^2})/2$. The ingoing derivative diverges in the strictly extremal stationary ansatz, which cannot be reached by an unqualified exchange of limits. [Jacobson](https://doi.org/10.1103/PhysRevLett.83.2699)

Two homogeneous transfer models with the same $k=3$, current hole fraction 0.1, ordinary dust 0.2, and donor fraction 0.7 give $q_0=+0.50$ and $-0.55$. The donor obeys $\dot\rho_X+3H(1+w_X)\rho_X=-3H\rho_b$, with $w_X=0,-1$, respectively. For positive masses the averaged dust stress requires an actual donor. A covariant point-particle interaction $m\propto\exp(\alpha\phi/M_{\rm Pl})$ with an exponential potential $V\propto\exp(-\lambda\phi/M_{\rm Pl})$ supplies one. At $(\alpha,\lambda)=(6,1)$ the attractor has $k=18/7,\Omega_b=4/49,q=-11/14$. A true black-hole coupling of that strength still requires a source of scalar charge. The common density normalization remains free. [Coupled quintessence](https://doi.org/10.1103/PhysRevD.62.043511)

## Observed clocks, stellar birth inventory and an independent falsifier

Use $M_{\rm birth}=M_{\rm now}(1+z_{\rm birth})^{-k}$. With the measured Gaia BH1 and BH2 masses and their companion median ages, universal $k=3$ gives inferred birth masses 1.62 and 1.13 solar masses in flat reference $\Lambda$CDM. At fixed central mass the reported quantiles bound the chance of falling below 2.2 solar masses between 50.0 and 84.15 percent for each star. The authors' sampled probabilities, including mass uncertainty and stellar priors, are 69.96 and 76.92 percent. For Gaia BH3 the central 32.70-solar-mass orbit and a coeval 13-Gyr-old remnant imply a birth mass of 0.0699 solar masses. A 2.2-solar-mass minimum allows 9.429 Gyr with $(H_0,\Omega_m)=(67.4,0.315)$. At 13 Gyr, raising the mass by three quoted standard errors leaves a three-standard-error age precision target of 1.14 Gyr in that specified expansion history. Since the clock dates a population, a later binary pairing alone neither dates nor rejuvenates the remnant. Independent provenance, growth onset, mass loss and age systematics matter. [Gaia BH1 and BH2 clocks](https://doi.org/10.1051/0004-6361/202346350) · [BH3 mass](https://doi.org/10.1051/0004-6361/202449763) · [ED-2 membership](https://doi.org/10.1051/0004-6361/202450425) · [Exchange formation](https://doi.org/10.1051/0004-6361/202450460)

With an independently known conserved matter density in a flat GR universe with nonnegative remaining densities, $t_{\rm since}\le2[1-\sqrt{m_{\min}/M_{\rm now}}]/(3H_0\sqrt{\Omega_m})$ for cubic growth. At the central BH3 mass the ceiling is 12.762 Gyr. At three mass standard errors above the mean, a conservative 13-Gyr clock would need approximately 0.026 Gyr one-standard-error precision for a three-error separation **even with physical matter density fixed**. At that increased mass the 13-Gyr clock requires $\Omega_m h^2\le0.14138$. Uncertainty in conserved matter density can erase the distinction. These targets are scenario sensitivities and carry no measured rejection significance. For an ideal fixed ephemeris, two angular-momentum prescriptions for the 11.6-year BH3 orbit give 2.55 to 2.64 seconds of accumulated timing residual over 20 years for $k=3$. Unknown initial period, orbital fitting, exchanges, torques and accelerations would need a real joint timing solution.

For an instantaneous stellar remnant fraction $f$, integrate the measured star-formation rate density with $(1+z)^{k-1}/H(z)$ over $0.02\le z\le15.5$. The first two overlapping Driver bins split at 0.07. Above redshift five we interpolate HST dust-corrected rates in logarithmic space, then integrate JWST luminosity densities in disjoint representative intervals from 8.5 to 15.5. The UV limit is magnitude −17. Adopt the authors' Salpeter-to-Chabrier divisor of 1.8 for the UV rates and the reported JWST luminosity conversion. A two-slope initial mass function is a separate illustrative retention calculation. For a fixed observed flux in a thin redshift slice, inferred luminosity density scales as $H(z)$; the corresponding elapsed-time factor cancels it. Refitting selection, dust, completeness and the luminosity function can change this cancellation.

The weighted stellar mass density at $k=3$ is $1.2923\times10^{10}$ solar masses per comoving cubic Mpc. Shifting all measured bins together by their listed errors gives $1.0745$ to $1.5547\times10^{10}$, a sensitivity envelope. The reference vacuum-equivalent density is $9.5192\times10^{10}$ in a common $H_0=70,\Omega_m=0.3$ benchmark. Even assigning every stellar birth mass in these bins to immediate remnants gives 13.58 percent of that reference. Keeping all initial mass above 20 solar masses in a Kroupa-like mass function gives 1.55 percent. For that choice, closing the balance with an extra seed population entirely at $z=15$ requires $2.29\times10^7$ solar masses per comoving cubic Mpc before cubic growth. Faint or obscured sources, earlier star formation, primordial seeds, accretion and top-heavy mass functions are meaningful alternatives. Farrah et al. explicitly varied high-redshift formation, mass function and accretion. This calculation does not place a universal upper bound on those scenarios. The separate estimated local supermassive-hole inventory is about $10^{-5}$ of the mass benchmark and does not count stellar remnants. [Driver et al.](https://doi.org/10.1093/mnras/stx2728) · [Bouwens et al.](https://doi.org/10.1088/0004-637X/803/1/34) · [Donnan et al.](https://academic.oup.com/mnras/article/533/3/3222/7742178) · [Farrah et al.](https://doi.org/10.3847/2041-8213/acb704)

## Reproduction and experimental status

From the verification directory, run the following against the locked project Lean and numerical environments.

~~~sh
(cd lean && lake env lean HoleExchange.lean)
python python/replay_hole_exchange.py
python python/exchange_inputs.py /tmp/cosmos-published-sources /tmp/cosmos-rebuilt-measurements
cmp inputs/hole-observations.json /tmp/cosmos-rebuilt-measurements/hole-observations.json
cmp inputs/hole-observations.zip /tmp/cosmos-rebuilt-measurements/hole-observations.zip
~~~

The replay checks nine physical calculations. Two independent integrations test the horizon drift and a separate exact product spacetime tests the limiting result. The clock inversions use closed forms and quadrature, and the stellar inventory uses quadrature in redshift and Gauss–Legendre integration in scale factor. The source audit rebuilt ten original scholarly releases and checksummed both input artifacts. The measurement archive preserves the numerical rows of four original tables, with the authors' source URLs and full-file hashes. The committed Lean audit lists each checked declaration. The six prospective protocols identify which stages were motivated by earlier analytic results. No Euclid or DESI observation entered the analysis. No outside group has replicated the new susceptibility calculation.

The next experiment takes the same conserved transition to an explicitly rolling adjustment field. It requires an independently fixed scalar coupling, a realistic cosmic history and perturbed initial conditions. A viable mechanism must explain how it reaches the low-curvature branch, how long it remains there in physical units, and which separate laboratory or astronomical measurement fixes the acceleration scale. For Octic, a fit to distances supplies none of those ingredients by itself.

A rolling scalar evades the equilibrium assumption. A compact dimension instead predicts a relation between density, radius and scalar mass. Supernovae distinguish two horizon prescriptions. [Laboratory lengths and cosmic acceleration](ROLLING-VACUUM.md)
