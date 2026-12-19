# What can carry the Octic pressure?

The late Octic expansion excludes a conserved isentropic perfect fluid as its material source in Einstein gravity. Any positive-enthalpy realization of that kind would have squared sound speed $-2$. The same expansion admits a single scalar with any positive subluminal rest-frame sound speed. For two such scalars, the published ACT DR6 lensing bandpowers give a covariance-weighted template separation of 0.043 standard deviations. This distinction between a mathematical exclusion, a physical degeneracy and a measured sensitivity changes what the homogeneous Octic model can claim.

The experiment and its rejection conditions were recorded before the numerical comparisons. We reused a previously archived distance calibration and kept the Euclid and DESI holdouts reserved. RCSLenS and the idealized low-redshift forecast are exploratory follow-ups to the ACT result. Our hypothesis and the new calculations have yet to undergo independent peer review. [Original protocol](OCTIC-FLUID-PROTOCOL.md) · [Formal statements](lean/OcticFluid.lean) · Experimental inputs (not in this repository; see README)

## The pressure response fixed by the first law

Set $c=1$. If the effective source is locally isentropic and has a single conserved number density $n\propto a^{-3}$, its energy density is a function $R(n)$ and $p=nR'-R$. At $R'\ne0$, the rest-frame sound speed is $c_b^2=dp/dR=nR''/R'$. A positive-enthalpy stable subluminal branch at $n>0$ therefore needs $R'>0$ and $0\le n R''\le R'$. This reasoning uses an additional matter assumption when applied to a homogeneous expansion equation from an emergent-gravity model. The general barotropic restrictions and their relation to purely kinetic scalar theories are established results. [Brown](https://doi.org/10.1088/0264-9381/10/8/017) · [Linder and Scherrer](https://doi.org/10.1103/PhysRevD.80.023008) · [Arroja and Sasaki](https://doi.org/10.1103/PhysRevD.81.107301)

For the late residual $r=C-D/n$ with $C,D>0$, its positive-density interval is $n>D/C$. Everywhere on this interval
$$
p=C-2r,\qquad r+p=D/n,\qquad c_b^2=-2.
$$
Pressure falls during a compression. Locally the two-derivative dispersion relation has $\omega^2\simeq-2k_{\rm phys}^2$. At $k=0.1\,h\,{\rm Mpc}^{-1}$, $a=1$ and $h=0.70$ the short-wave growing mode has an e-folding time of 32.95 Myr. A fractional seed of $10^{-5}$ formally reaches order unity in 379 Myr when Hubble evolution and backreaction are neglected. This illustrates a material instability within the range of the effective description. The expression for divided sound speed ceases to apply at $D=0$, where the residual is constant. Reversing the sign of $D$ makes the enthalpy negative.

A minimal quartic regularization, treated as an exact test dispersion $\omega^2=-2p_{\rm phys}^2+p_{\rm phys}^4/M^2$, leaves an unstable band with maximal growth rate $M$. On its propagating band $t=p_{\rm phys}^2/M^2>2$, the squared group velocity is $4(t-1)^2/(t-2)\ge16$, with equality at $t=3$. The phase velocity is at most one only for $2< t\le3$. This result applies to the specified quartic law. The causal front of a UV completion requires its full dispersion and initial-value problem.

## The normalized bounce

Let the normalized volume be $x=1/n$ and set $E=-A+B-C+D$. Interpreting the full function as an effective energy density gives
$$
R=C-D/n+A n^2+E n^3-Bn^4,\quad
R'=D/n^2+2An+3En^2-4Bn^3,\quad
R''=-2D/n^3+2A+6En-12Bn^2.
$$
At the normalized bounce $R(1)=0$ and $R'(1)=-(A+B+3C-4D)$. A nondegenerate bounce with $4D< A+B+3C$ fails positive enthalpy there. This is the usual flat-Einstein-gravity obstruction to a bounce with positive null energy, applied to the normalized expansion. At the other simple zero $t\in(0,1)$ set $S=1+t+t^2+t^3$. Substitution gives
$$
D S=A t^3+B t^4+C t(1+t+t^2),\qquad
tS R'(t)=(1-t)[A t^2(t^2+2t+3)+B t^3(t^3+2t^2+3t+4)+C(3t^2+2t+1)].
$$
This is strictly positive for positive $A,B,C$. Thus a slope zero occurs between the endpoints under the nondegeneracy hypothesis. Treating physical dust outside the effective bounce fluid changes the matter assignment. Interpreting $R+Mn$ as a single isentropic density shifts its derivative by $M$ and leaves the second derivative unchanged.

For the fixed benchmark $A=B=C=1$ and $D=0.1$, the allowed interval runs from $n=0.09912254475$ to 1. The maximum of $R$ is 0.87966957 at $n=0.54101203$. Exact rational isolation and an independent floating-point root solve agree. On all $n>0$,
$$
R''=-1/(5n^3)+2-27n/5-12n^2<0.
$$
Below $n=1/3$, $1/(5n^3)\ge 27/5$. Above this value the two polynomial terms exceed 2 in magnitude. Positive enthalpy and nonnegative squared sound speed are consequently incompatible at every point of this benchmark, including any added linear dust term in the same density. This pointwise conclusion depends on the couplings. For $A=C=1/1000$, $B=1000$, $D=12514/138875$, the outer zero is $1/10$ and the interior point $n=101/1000$ has positive density, positive enthalpy and $c_b^2=0.88286470$. The example is a homogeneous counterexample to extrapolating the benchmark's concavity to every choice of couplings. [Exact root certificates and numerical checks](results/octic-branch.json)

## Identical clocks, different kinetic terms

For a generally covariant scalar action with pressure $P(X,\phi)$ and $X=-\nabla_\mu\phi\nabla^\mu\phi/2$, the density is $2XP_X-P$ and the characteristic speed around a timelike homogeneous field is $P_X/(P_X+2XP_{XX})$. Write $h=\rho+p>0$. Choose the field clock $\phi=t$ and $X_0=1/2$. For any prescribed $0< s\le1$, set $m=(1+1/s)/2$ and
$$
P=K(\phi)X^m-U(\phi),\quad K=\frac{h}{2mX_0^m},\quad U=\frac{h}{2m}-p .
$$
On the clock trajectory this gives the required pressure, density and $c_s^2=s$. For $X>0$ the gradient and time kinetic coefficients are both positive. The $s=1$ member is locally equivalent to a canonical scalar after field redefinition. The functions depend on the chosen homogeneous history. This supplies classical constructions over the positive-enthalpy interval. Properties such as the strong-coupling scale for very small $s$ require additional analysis. [Garriga and Mukhanov](https://doi.org/10.1016/S0370-2693(99)00602-4)

Lean checks the equivalent local polynomial $P=p+h(X-X_0)+h(1/s-1)/2 (not in this repository; see README)^2$. On the clock, $P_X=h$, $P_X+2X_0P_{XX}=h/s>0$, and the field equation is $\dot h-\dot p+3Hh=0$, or energy conservation. Smooth time dependence in $s$ is possible without changing this background equation. Stable completions have an intrinsic pressure perturbation $\delta p_{\rm nad}=(s+2)\delta\rho_{\rm rest}$. No second matter field is required for this freedom.

A microscopic illustration uses the homogeneous radial equation $r''=Q^2/r^3+1.5r+4.5r^5-0.6r^7$ with $Q^2=1.5$. Two spatial extensions in relational coordinates replace the Cartesian equation by $\mathbf v''=F(\mathbf v)+g\nabla^2\mathbf v$, with $F=[1.5+4.5|\mathbf v|^4-0.6|\mathbf v|^6]\mathbf v$. Both arise from ordinary local actions with the same radial potential and a different coefficient of the positive spatial-gradient energy. At volume $|\mathbf v|^2=1.6$ their homogeneous trajectories agree. A unit initial radial mode with $k=6$ produces volume responses 3.71587 and 1.40582 for $g=1/4$ and $g=1$. The tangent equations reproduce the opposite-seed finite differences of a nonlinear periodic field on 24 and 48 grid points, with errors below $1.8\times10^{-8}$ in the Cartesian modes. The background radial and Cartesian solutions agree to $4.2\times10^{-11}$ in volume.

These two extensions are constructions we supplied. Calibrating the rods against ordinary matter and deriving both gradient and temporal coefficients from a constrained microscopic action are open. An uncalibrated spatial coordinate can absorb a common speed rescaling. The ratio of propagation speeds of two sectors on the same rods is invariant under common clock and rod rescalings. The published GFT literature supplies a motivation and an independently specified model. It does not establish either of our rod coefficients. [Pang and Oriti](https://doi.org/10.1088/1361-6382/adecdb) · [Full nonlinear test](results/octic-rods.json)

## ACT measurement and independent perturbations

Across the four values $s=1,10^{-2},10^{-4},10^{-6}$ we fixed the expansion, primordial amplitude, tilt and particle densities. The archived DES-Dovekie Octic fit has $H_0=67.15409$ km/s/Mpc and $1+w_0=0.1001534$. Its previously fitted constant-density reference uses its own parameters including $H_0=68.21610$. The second benchmark fixes $\Omega_m=0.30$, $H_0=70$, $w_0=-0.9$ and zero massive neutrinos. This is a conditional diagnostic of perturbations. We import only published parameter summaries from the previous fit. The archive names and normalizations are pinned. Parameters and source commit (not in this repository; see README)

We computed convergence power $C_L^{\kappa\kappa}=[L(L+1)]^2C_L^{\phi\phi}/4$ and used the ACT-only v1.2 CMB-marginalized baseline, $40\le L\le763$. All ten retained windows and their covariance are applied in the likelihood. A separate window multiplication, Cholesky solve and generic-likelihood Hartlap factor $(796-10-2)/795$ agree with the official ACT implementation to $1.5\times10^{-14}$ in $\chi^2$. The default of 792 simulations in the high-level Cobaya wrapper changes the separation by less than 0.004%. HMCode 2020 supplies the baseline nonlinear matter prescription. We repeated the endpoints in linear theory and with denser numerical settings and a smaller early-time offset in $1+w$. [ACT measurement](https://doi.org/10.3847/1538-4357/acfe06) · [Official data release](https://lambda.gsfc.nasa.gov/product/act/actadv_dr6_lensing_lh_info.html) · [ACT likelihood source](https://github.com/ACTCollaboration/act_dr6_lenslike/tree/5d54308ec60acbf545fd4e46a10091cc6f8a2237)

| Fixed comparison | Template separation | After fitting relative amplitude | Largest band shift |
|---|---:|---:|---:|
| Calibrated Octic, canonical to $s=10^{-6}$ | 0.04281 | 0.01569 | 0.1950% |
| Same comparison, refined settings | 0.04281 | 0.01570 | 0.1950% |
| Same comparison, linear theory | 0.03968 | 0.01745 | 0.1919% |
| Independent background benchmark | 0.04761 | 0.01754 | 0.2050% |
| Distance-fitted constant to calibrated canonical Octic | 0.41389 | 0.08180 | 1.5635% |

The separation is $\sqrt{\Delta^{T}C^{-1}\Delta}$ with the released precision correction. At the fixed fitted backgrounds the data give $\chi^2=18.316$ and 18.119 for the two extreme sound speeds and 16.693 for the constant reference. With an arbitrary overall amplitude these become 13.502, 13.477 and 13.493. These differences do not constitute a detection of sound speed. Uniformly shrinking current band errors at fixed correlation and fixed templates would require approximately 70-fold better precision for a three-standard-deviation endpoint separation, or 191-fold after profiling the amplitude. ACT has been examined elsewhere in this project. This calculation uses it outside the distance fit without claiming a pristine prospective validation. [All 14 predictions](results/octic-sound-spectra.json) · [Bandpowers, likelihoods and checks](results/octic-act.json)

An independent Newtonian-gauge integration uses pressureless matter and a scalar fluid in a flat, radiation-free benchmark. It evolves $\delta_m$, $u_m=\theta_m/\mathcal H$, $d_e=\delta_e/(1+w)$ and $u_e$ with the linear relativistic constraints. The density and pressure terms simplify to
$$
\frac{d d_e}{d\ln a}=-u_e+3\Phi_{,\ln a}-3(s+2)\left(d_e+3u_e/K^2\right),\qquad K=k/\mathcal H .
$$
The zero-sound limit in the common matter-comoving frame obeys $y_{,\ln a}+6y=D_{m,\ln a}$. It retains a weighted history of matter growth. A power-law growing mode $D_m\propto a^f$ has the regular solution $y/D_m=f/(6+f)$. Numerically the zero-sound ratio today is 0.09032 for the fixed background. Comparing the cold-to-canonical growth and Weyl transfer ratios with both runs normalized at $z=2$ controls the initial spectrum and gauge normalization. Across five $k$ from 0.001 to 0.1 per Mpc, the absolute differences between solvers are below $10^{-5}$. The independent calculation omits radiation and massive neutrinos and tests the separate massless-neutrino benchmark. The CAMB transfer fields are evaluated at explicit redshifts and wavenumbers. [Linear Einstein equations](https://doi.org/10.1086/176550) · [Independent solver and residuals](results/octic-independent.json)

## A measurable low-redshift target and its degeneracies

Define $Q=1+\rho_e\Delta_e/(\rho_m\Delta_m)$ using rest-frame comoving densities, general relativity and zero anisotropic stress. At $k=0.03\,{\rm Mpc}^{-1}$ the fixed-background cold-minus-canonical differences in $Q$ are 0.02102 today, 0.01501 at $z=0.067$ and 0.001203 at $z=0.698$. A measurement of $Q$ requires an independent calibration of the matter source. A slip-free freely varying effective Poisson coupling $\mu=1+\rho_e\Delta_e/(\rho_m\Delta_m)$ can duplicate the same source for a smooth dark sector at the same geometry. This is an algebraic degeneracy of the linear force law. Whether a covariant gravity model can realize the required coupling and all other observables is a separate test.

A closer observational statistic is $E_G$, which combines lensing, clustering and velocities. We projected the linear mass and Weyl cross spectra with the compensated annular kernel $J_2(kR)-(R_0/R)^2 J_2(kR_0)$ and $R_0=1.5\,h^{-1}$ Mpc. We used constant deterministic galaxy bias, infinitesimally thin redshifts, infinite line-of-sight projection and the scale-averaged $f\sigma_8/\sigma_8$ for the redshift-space velocity calibration. A second convention weights the velocity directly with the annular kernel. Exact survey redshift distributions, nonlinear bias, survey-specific velocity windows and estimator covariance would be necessary for a full RCSLenS likelihood. Our ACT likelihood above includes the released windows and covariance.

| Redshift | Canonical $E_G$ | Cold $E_G$ | Published measurement |
|---|---:|---:|---:|
| 0.57 | 0.39480 | 0.39542 | $0.30\pm0.07$ |
| 0.32 | 0.44842 | 0.45026 | $0.48\pm0.10$ |
| 0.067 | 0.54748 | 0.55449 | Forecast |

Model entries use the 20 $h^{-1}$ Mpc annulus. Blake et al. report constant fits over 10–50 $h^{-1}$ Mpc at their two effective redshifts. Across our six annuli the model separation reaches only 0.0185 of their reported uncertainty at $z=0.32$ and 0.0089 at $z=0.57$. At $z=0.067$ and 20 $h^{-1}$ Mpc the absolute target error for a three-standard-deviation separation of these fixed templates is 0.00234, about 0.43% of the predicted value. This is an observable target conditional on the benchmark, gravity and calibration. [Blake et al.](https://doi.org/10.1093/mnras/stv2875) · [Projected curves and stability checks](results/octic-annuli.json)

A separate optimistic forecast uses two co-spatial three-dimensional maps over half the sky, $0.03< z< 0.30$, $0.01< k< 0.1\,{\rm Mpc}^{-1}$. Their noiseless responses to the same growing mode are $1,Q$. For uncorrelated noise powers $n_m,n_L$ in units of local matter power, the information per real mode on $Q$ after profiling the underlying amplitude is $1/(n_L+Q^2n_m+n_m n_L)$. We checked this against a direct Gaussian covariance Fisher calculation. Integrating 58,527 effective modes, with $n_m=n_L=0.10$, gives template separations of 4.20 with known relative gain, 1.17 with free constant gain, 0.19 with free constant and linear redshift drift, and 0.021 with an independent gain in every shell. For a three-standard-deviation target, the maximum tolerable equal noise-to-signal **power** ratio is 0.188, 0.0157, 0.000423 and 0.00000516 respectively. These are idealized requirements on reconstructed fields. No existing survey noise, mask or three-dimensional reconstruction performance is presumed. [Multiple-tracer method](https://doi.org/10.1088/1475-7516/2009/10/007) · [Forecast inputs and results](results/octic-tomography.json)

## The acceleration scale

Multiplying $C$ and $D$ by the same factor rescales the energy density and preserves the dimensionless equation-of-state history and the sound-speed exclusion. More directly, add a uniform energy density $J$ with pressure $-J$ while keeping the other local matter states fixed. In Einstein gravity this leaves the material enthalpy and its pressure derivatives unchanged and shifts the local isotropic geodesic-deviation coefficient by $8\pi GJ/3$. This is the difference in relative acceleration per unit separation of neighboring freely falling observers in homogeneous spacetime, in $c=1$ units. Inferring an independently normalized cosmological acceleration from a chosen fluid sound speed remains impossible in this family. A microscopic matching calculation would change the paper if it fixed $C$ and the vacuum response using inputs measured without cosmic acceleration, or fixed the spatial response tightly enough for a new falsification.

## Reproduction

From the research root, run the following in the environment recorded with the replay. It recreates the results in a separate temporary tree using the archived ACT data, the licensed source of the released likelihood and the two published RCSLenS summary points.

```sh
python verification/python/reproduce_octic_fluid.py
cd verification/lean
lake env lean OcticFluid.lean
```

The four selected ACT data members and original archive hash are catalogued alongside a separately packaged BSD-licensed likelihood. The numerical audit recreates seven result tables and the angular spectra. Formal checking covers the explicitly stated calculus and algebra, including the sign and endpoint theorems. The survey measurements and the physical assumptions that connect the equations to the sky stand on separate evidence. Input manifest (not in this repository; see README) · [Clean replay](results/octic-replay.json)
