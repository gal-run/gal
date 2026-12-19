# Spectator volume and a present-data test of condensate expansion

**Research question.** Can the compact Neutral Sextic Condensate Model sustain a positive constant Hubble rate when spectators contribute to physical volume? Is the earlier sampled $a(t)\propto t^{4/3}$ regime compatible with the measured distances if it already operates through the observed interval?

A positive constant Hubble limit is excluded for the finite quadratic closure with fixed positive quadratic spectator volume and a conserved canonical scalar clock. In the compact intrinsic volume convention, only the half-spin spectator carries volume. DESI DR2 distances reject the benchmark that extends $t^{4/3}$ expansion through the measured interval. A transient model would need to predict when its accelerating regime begins.

## Conditional theorem with spectator volume

Let $R=|z|$ measure the condensate amplitude. The finite set of mode functions $F_s$ and their derivatives $P_s=F_s'$ carries the spectator covariances. Primes denote derivatives with respect to the scalar clock $\chi$. The [coupled equations](GFT-CLOCK-FEEDBACK.md) give $F_s''=-D_s(z)F_s$ with $\|D_s\|\le C(1+R^3)$. The condensate force is bounded by $C(1+R^4+R^2\sum_s\|F_s\|^2)$. Constants can depend on the fixed model and initial state.

Consider a volume consisting of a positive condensate weight $vR^2$ and a fixed positive semidefinite quadratic form in the centered spectator coordinates and momenta. A fixed normal-ordering subtraction is allowed. For some $v>0$ and finite $C$, suppose

$$
vR^2-C\le V\le C\left(1+R^2+\sum_s(\|F_s\|^2+\|P_s\|^2)\right).
$$

A homogeneous canonical massless scalar has the proper-time kinetic action $\tfrac12\int V\dot\chi^2\,dt$. Shift symmetry gives the conserved momentum $\pi_\chi=V\dot\chi>0$. The effective dictionary assumes this canonical matter law and uses the same $V$ in $H=\dot V/(3V)$. Deriving this law in the full microscopic theory remains an independent problem. [Scalar-clock convention](https://arxiv.org/abs/1602.05881) · [Relational Hamiltonian quantization](https://arxiv.org/abs/1810.01259)

Suppose $H(t)\to h>0$. Volume grows at least exponentially at sufficiently late proper time, so $\chi$ tends to a finite endpoint $\chi_*$. Writing $\delta=\chi_*-\chi$, integration of $(1/V)'=-3H/\pi_\chi$ gives $V\sim \pi_\chi/(3h\delta)$. The lower volume bound implies $R=O(\delta^{-1/2})$.

In the Volterra equation for $F_s$, the kernel $(\chi-u)D_s(u)$ is bounded by $C(\chi_*-u)^{-1/2}$, which is integrable. Grönwall's inequality bounds each $F_s$. It follows that $z''=O(\delta^{-2})$, then $z'=O(\delta^{-1})$, and finally $R=O(1+|\log\delta|)$. With this sharper estimate the stiffness itself is integrable, since $\|D_s\|=O(1+|\log\delta|^3)$. The mode equation now bounds every $P_s$ as well. Thus $V=O(1+|\log\delta|^2)$, which contradicts $V\sim \pi_\chi/(3h\delta)$.

The argument allows both position and momentum variances in the spectator volume. Its scope is the finite quadratic closure, fixed volume weights, and conserved canonical matter clock. A nonlinear or continuum completion has its own equations.

## Intrinsic volume in the retained spin sectors

Use the intrinsic tetrahedral normalization $V_{\mathrm{tet}}=\sqrt{|q_{123}|}$, where $q_{123}=\mathbf J_1\cdot(\mathbf J_2\times\mathbf J_3)$. A common volume factor is suppressed. On the invariant subspace the other triples agree up to signs. This convention leaves the separate vertex embedding factor outside the calculation. [Ashtekar and Lewandowski](https://arxiv.org/abs/gr-qc/9711031)

Direct tensor-product multiplication and the independent identity $q_{123}=(i/4)[(\mathbf J_1+\mathbf J_2)^2,(\mathbf J_2+\mathbf J_3)^2]$ give the same matrices. The two all-half-spin invariant states have oriented eigenvalues $\pm\sqrt3/4$ and equal positive intrinsic volumes $3^{1/4}/2$. The one-dimensional invariant sector with a single spin $3/2$ has zero triple product in each of the four mixed slots. The four mixed modes still enter the evolution.

The numerical replay uses two examples of spectator volume with the all-half-spin volume weight set to one. The first takes half the coordinate covariance trace. The second takes the number expectation of two real oscillators in a fixed reference basis of gap $\mu$. This gives $(\mu\|F\|^2+\mu^{-1}\|P\|^2)/2-1$. The calculation uses each volume in the canonical clock conversion. A map from the reference oscillators to microscopic GFT creation operators is still required to select a physical dictionary.

Across three preparations at $64R_c$, the coordinate contribution is $3.12\times10^{-5}$ to $1.08\times10^{-4}$ of the condensate volume. The oscillator-number contribution reaches 2.96 to 10.22 times the condensate volume. Its proper-time Hubble rates there are 0.20 to 0.51 times the condensate-only rates. The two integrators agree within $3.2\times10^{-11}$ relative across the sampled cases. This sensitivity concerns the finite-time prediction. Both prescriptions fall within the exclusion theorem. [Volume spectrum and replay](results/gft-volume-clock.json)

## Distance benchmark from public observations

For the flat power-law benchmark $a(t)\propto t^{4/3}$, $E(z)=(1+z)^{3/4}$, $H_0D_H/c=E^{-1}$, and $H_0D_M/c=4[(1+z)^{1/4}-1]$. Fit the same overall BAO amplitude $c/(H_0r_d)$ for every model. Supernova magnitudes have a free absolute offset. Flat $\Lambda$CDM fits $\Omega_m$, and the flat evolving model adds $w_0,w_a$ in $w(a)=w_0+w_a(1-a)$. The supernova samples enter separately because their observations and calibration can overlap.

Use the project's pinned public DESI DR2 BAO likelihood and pinned Pantheon+, DES-Dovekie and Union3 covariance products. The covariance is retained in every fit. A direct full-covariance evaluation of each fitted history agrees with the fast supernova calculation within $1.41\times10^{-4}$ in $\chi^2$. The current Unite paper defers its public likelihood until journal acceptance. [DESI DR2 likelihood](https://arxiv.org/abs/2503.14738) · [Pantheon+](https://arxiv.org/abs/2202.04077) · [DES-Dovekie](https://arxiv.org/abs/2511.07517) · [Union3](https://arxiv.org/abs/2311.12098) · [Supernovae Unite](https://arxiv.org/abs/2609.05053v2)

| Data | Fixed power law $\chi^2$ | Flat $\Lambda$CDM $\chi^2$ | Evolving model minus flat $\Lambda$CDM |
|---|---:|---:|---:|
| DESI DR2 BAO, $z\le2.33$ | 1364.93 | 10.27 | −4.65 |
| DESI DR2 BAO, $z< 1$ | 33.17 | 8.52 | −4.64 |
| Full BAO and Pantheon+ | 2777.98 | 1416.14 | −4.86 |
| Full BAO and DES-Dovekie | 3001.88 | 1645.28 | −7.16 |
| Full BAO and Union3 | 1390.96 | 38.81 | −10.03 |

As a check independent of the overall scale, form $D_M/r_d-\mathcal R(z)D_H/r_d$ at the six paired redshifts, where $\mathcal R(z)$ is the fixed power law's predicted $D_M/D_H$. The covariance of the contrasts follows by a linear transformation of the full BAO covariance. The six-bin result has $\chi^2=188.17$ for six degrees of freedom. Below redshift one the three paired bins have $\chi^2=13.34$ for three degrees of freedom. The contrasts reuse the same BAO measurements. Fitting a free power-law index to all 13 measurements gives an index of 1.096 and a $\chi^2$ of 96.97. The fixed extrapolation fails without selecting $H_0$ or $r_d$.

![Scale-independent BAO distance ratios and sensitivity of conditional Hubble histories to spectator volume](../whitepaper/figures/present-data-condensate.png)

**BAO shape and conditional volume.** The left panel shows marginal propagated ratio errors for display. The contrast test uses the full transformed covariance. The right panel compares the oscillator-number proper-time Hubble rate with the condensate-only rate for three preparations.

The improvement for the two-parameter evolving fluid varies by supernova compilation. These values compare best fits in the specified parameter box. The BAO-only minima reach a box edge. The comparison uses the distance likelihood and a free ruler amplitude. A claim about time-varying dark energy requires early-universe and growth likelihoods and a model comparison that accounts for the extra parameters. [Machine-readable fits and cross-checks](results/current-distance-benchmark.json)

## Reproduction and scope

From the Imagined Cosmos directory, run the scripts with NumPy, SciPy and SymPy installed. For the distance calculation, supply the pinned public supernova files specified by the existing preparation script.

    python verification/python/gft_volume_clock.py
    python verification/python/current_distance_benchmark.py --raw-sn /path/to/pinned/raw-data

The distance test eliminates the constant-index extrapolation. A predictive alternative needs a physical volume and clock map, a controlled model for the onset and perturbations of acceleration, and an independently fixed scale. The designated Euclid and DESI data remained frozen.
