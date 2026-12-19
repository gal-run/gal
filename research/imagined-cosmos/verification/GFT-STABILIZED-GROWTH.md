# Galaxy growth for a canonical scalar with the octic background

## A canonical realization of the distance fit

The late-time density used in the distance comparison is $\rho_\phi=3M^2(C-Da^3)$, where $M$ is the reduced Planck mass and $C,D>0$ here denote coefficients of $H^2$ in physical units. With matter and radiation held separately conserved, a canonical scalar gives exactly this density history whenever $\rho_\phi>0$ if
$$
 \dot\phi^2=3M^2Da^3,\qquad
 U(a)=3M^2\left(C-\frac32 Da^3\right).
$$
On the expanding branch $\dot\phi$ has one sign, so integrating $\dot\phi/H$ with respect to $\log a$ specifies a potential $U(\phi)$ over the observed interval. Perturbations have the canonical positive gradient term and rest-frame sound speed one. That identifies a controlled fluid prescription for linear perturbations over the observed range. It leaves the ultraviolet completion and the physical value of $C$ unspecified.

When matter and radiation are omitted, the field history can be integrated in closed form. For $s=\sqrt3(\phi-\phi_0)/(2M)$, one obtains $\sin^2s=Da^3/C$ and
$$
 U(\phi)=3M^2C\left(1-\frac32\sin^2s\right).
$$
The potential stays finite at the turnaround. This expresses the same expansion as the octic density with conventional matter dynamics. It supplies a check against interpreting the fitted distance shape as evidence for an underlying quantum geometry.

## Predictions at fixed distance-fit parameters

We use the constant-density and positive-octic backgrounds from the five separate acoustic-scale analyses. The observable transfer calculation uses CAMB 1.6.5 with a flat geometry, one massive neutrino of $0.06$ eV, and $\ln(10^{10}A_s)=3.044$, $n_s=0.9649$ from the Planck baseline. The growth data enter only after these background and primordial parameters are fixed. The dependence of $f\sigma_8$ on $A_s$ is also evaluated at the two marginal three-standard-deviation endpoints. Those numerical variations hold the other parameters fixed. [Planck Collaboration, *Astronomy & Astrophysics* 641, A6 (2020)](https://doi.org/10.1051/0004-6361/201833910) · [Lewis, Challinor and Lasenby, *The Astrophysical Journal* 538, 473 (2000)](https://doi.org/10.1086/309179)

The exact function is $w(a)=-1+fa^3/(1-fa^3)$ for $f=D/C$. In the fluid integration we add $10^{-6}$ to $w$ to keep the early-time numerical system away from division by $1+w=0$. The analytic rate and numerical rate agree to within $5\times10^{-5}$ at all evaluated redshifts. For the DES-Dovekie fit, doubling the table resolution and increasing transfer accuracy changes $f\sigma_8$ by at most $1.17\times10^{-5}$. With the exact $w(a)$ and the parametrized post-Friedmann integrator, the largest difference from the refined fluid calculation is $2.11\times10^{-7}$. A standard Planck control gives $f\sigma_8(0.38)=0.47710$, compared with its published $0.4772$.

We compare our predictions to the published consensus likelihoods for the BOSS and eBOSS luminous red galaxy bins and the eBOSS quasar bin. The data include both distances and $f\sigma_8$. Results below use the marginal growth blocks of the released covariance. We also evaluate each joint distance-and-growth block separately. Shared survey volume and parameter calibration prevent treating these block scores as a new global discovery statistic. [SDSS-IV eBOSS, *Physical Review D* 103, 083533 (2021)](https://doi.org/10.1103/PhysRevD.103.083533) · [Released consensus likelihood files](https://github.com/CobayaSampler/bao_data/tree/bb0c1c9009dc76d1391300e169e8df38fd1096db)

| Background fit | LRG growth, constant | LRG growth, octic | QSO growth, constant | QSO growth, octic |
|:---|---:|---:|---:|---:|
| Acoustic scale and BAO | 0.98 | 1.02 | 3.73 | 3.82 |
| With Pantheon+ | 0.95 | 1.28 | 3.70 | 4.22 |
| With DES-SN5YR | 0.93 | 1.66 | 3.68 | 4.66 |
| With DES-Dovekie | 0.94 | 1.36 | 3.70 | 4.33 |
| With Union3 | 0.96 | 1.73 | 3.71 | 4.73 |

Entries are $\chi^2$ values for the fixed growth predictions. In the recalibrated DES case, the predicted $f\sigma_8(0.698)$ drops from $0.457$ to $0.446$, and at $z=1.48$ it drops from $0.376$ to $0.369$. The finite phase gives higher (worse) growth $\chi^2$ in every comparison, with differences well below the resolving power of this check. The growth data therefore provide no independent preference for the octic background. Neither this canonical perturbation calculation nor the distance likelihood determines the underlying vacuum-energy scale. [Boltzmann and covariance replay](results/gft-stabilized-growth.json)

The canonical scalar gives one allowed pressure response at this expansion history. An isentropic fluid has squared sound speed −2, while positive-kinetic scalar actions can have different rest-frame speeds at the same expansion. We test this freedom with the measured ACT lensing bandpowers and with annular galaxy lensing and velocity predictions. [Octic pressure and its observable tests](OCTIC-FLUID.md)
