# What released distances can predict about a missing redshift

The constant-density background and the positive octic hypothesis each predict a relation between expansion and redshift. A model can improve a fit by spending an extra parameter. A prediction for an omitted slice asks a different question. We use the 13 DESI DR2 baryon acoustic oscillation (BAO) distance ratios and their released Gaussian covariance, divided into seven effective redshifts. All seven redshifts had previously entered the research program. This exercise therefore measures retrospective predictive performance. Independent future observations remain available for a prospective test. [DESI Collaboration, Physical Review D 112, 083515 (2025)](https://doi.org/10.1103/tr6y-kpc6)

## Distances without an absolute ruler calibration

For the positive octic background write $a=(1+z)^{-1}$ and $E=H/H_0$. Flatness and separate matter conservation give

$$
E^2(a)=\Omega_m a^{-3}+\Omega_r a^{-4}
+(1-\Omega_m-\Omega_r)\{1+\beta(1-a^3)\}.
$$

Here $\beta$ is the past increase in dark density relative to its present value. The earlier paper parameter is $f=\beta/(1+\beta)$. Constant density follows at $\beta=0$. We keep $\Omega_r/\Omega_m=4.18\times 10^{-5}/0.1430$. For a sound horizon $r_d$, the dimensionless acoustic scale $s=c/(H_0r_d)$ multiplies every distance prediction. The radial distance is $D_H/r_d=s/E(z)$, the transverse distance is $D_M/r_d=s\int_0^z dz'/E(z')$, and the isotropic distance is $D_V/r_d=[z(D_H/r_d)(D_M/r_d)^2]^{1/3}$. This likelihood alone cannot separate $H_0$ from $r_d$.

We integrate the common multiplicative scale analytically with a proper uniform prior on $[23,39]$. Numerical quadrature marginalizes a uniform matter fraction on $[0.16,0.48]$ and a uniform octic amplitude on $[0,b]$. The benchmark is $b=0.50$, with $0.25$ and $1.00$ as prior sensitivity tests. These priors define a geometric benchmark. A microscopic prior would require a physical measure for the underlying coupling.

## Seven conditional predictions

For each model $M$ and each redshift block $g$, the predictive score is $\log p(y_g\mid y_{-g},M)=\log p(y\mid M)-\log p(y_{-g}\mid M)$. Each evidence integrates its normalized Gaussian likelihood under the same priors, using the full covariance or its corresponding training submatrix. The conditional mean also accounts for cross-block measurement correlations. The displayed predictive standard deviation includes parameter variation and conditional observational noise. The overlapping training samples make the sum a cross-validation score. It has no interpretation as a log Bayes factor between the full-data models. [Geisser and Eddy, JASA 74, 153–160 (1979)](https://doi.org/10.1080/01621459.1979.10481632)

At the benchmark, the summed octic-minus-constant log score is **+0.451**. The largest positive contributions come from $z=0.510$ and $0.706$. The $z=0.934$ and $2.330$ slices favor constant density. Different redshift ranges therefore pull in different directions, and a free evolution amplitude makes the result sensitive to the range given to it.

| Maximum amplitude $b$ | Sum of octic minus constant log scores |
|---:|---:|
| 0.25 | +0.690 |
| 0.50 | +0.451 |
| 1.00 | -0.771 |

Changing the integration order moved every quoted score and the total by at most 1.9e-05. An independent direct quadrature recovers the predictive Gaussian density and moments on a control with nonzero cross-block covariance. At matched densities and acoustic scale, the dimensionless prediction reproduces the original physically calibrated distance code. [Calculation and complete covariance](../verification/results/survey-prediction.json)

## A growth measurement that could distinguish the histories

A prospective observable is $R(z)=[f(z)D(z)]/[f(0.10)D(0.10)]$, with $D$ the matter growing mode and $f=d\ln D/d\ln a$. This is also the ratio of $f\sigma_8$ at the two redshifts when the growth is scale independent. The unknown present fluctuation amplitude cancels. We assume general relativity, conserved pressureless matter and smooth dark energy on subhorizon scales. The gravitational field equations of the proposed microscopic interaction have yet to establish that completion. The forecast consumes no measured growth central values. [Hamilton, MNRAS 322, 419 (2001)](https://academic.oup.com/mnras/article/322/2/419/963632) · [eBOSS Collaboration, Physical Review D 103, 083533 (2021)](https://doi.org/10.1103/PhysRevD.103.083533)

We evolve the growing mode across each BAO-weighted parameter distribution and convolve the predicted log ratio with hypothetical independent Gaussian error of 0.01 or 0.02. Equal prior probabilities for the two models give at most one bit of expected information. We evaluate the Jensen–Shannon divergence of the two full posterior predictive mixtures. The scanned redshifts are 0.35, 0.50, 0.80, 1.10, 1.50 and 2.00. At both assumed precisions, $z=0.35$ ranks first for all three priors. At the benchmark its mean ratio is 1.0671 for constant density and 1.0456 for the octic hypothesis. The expected discrimination is 0.350 bit at 1% and 0.146 bit at 2%. These values condition on an independent ratio measurement, including its reference-bin uncertainty. An observing proposal must establish the attainable joint covariance and account for shared modes and sample selection. New interactions that alter the perturbation law can change the ranking.

An existing low-redshift pair illustrates the precision requirement. The 6dF Galaxy Survey gives $f\sigma_8=0.423\pm 0.055$ at $z=0.067$. The BOSS/eBOSS consensus gives $f\sigma_8=0.4974\pm 0.0451$ at $z=0.38$. For these two published errors, first-order propagation gives an uncertainty of 15.9% in their log ratio if their correlation is zero. Even at correlation $+1$ the uncertainty is 3.9%. Their effective redshifts differ from the proposed pair. This precision check uses these two releases only, without a joint likelihood or a covariance assumption for model selection. [6dFGS low-redshift growth measurement](https://academic.oup.com/mnras/article/423/4/3430/1747727) · [BOSS/eBOSS consensus](https://doi.org/10.1103/PhysRevD.103.083533) · [Precision calculation](../verification/results/public-growth-precision.json)

The largest change between the two integration resolutions was 1.2e-08 bit. Varying the growing-mode start from $z=29$ to $69$ moved the log ratio by at most 7.5e-06 across three control points. The independent matter-plus-vacuum growing-mode integral agrees within 4.5e-09 in log ratio when the radiation contribution is removed. [Forecast values](../verification/results/survey-growth-forecast.json)

![Conditional distance scores by withheld slice and prospective information from independent growth ratios](../whitepaper/figures/survey-prediction.png)

**Distance prediction and growth forecast.** Panel A shows the contribution of each omitted public DESI redshift slice to the distance score for $b=0.50$. Panel B shows expected information under a hypothetical independent growth-ratio measurement with the stated precision. The forecast supplies a target for validation. The absolute acceleration scale and its microscopic cause remain open.

## A second growth redshift tests an ambiguity

The growth forecast assumes general relativity with smooth dark energy. To test how much of the prediction follows from that assumption, keep the constant-density expansion rate and change only the effective gravitational strength in the linear dust equation. Write $x=\ln a$, $D'=dD/dx$ and $\mu(a)=1+\gamma a^3$. Then

$$
D''+[2+d\ln H/dx]D'-\tfrac32\mu(a)\Omega_m(a)D=0.
$$

This is a phenomenological response with no action, lensing law or external gravity constraints assigned. The BAO distance likelihood and its posterior over background parameters stay fixed. We solve for one $\gamma$ in $[-0.5,0.5]$ that matches the octic hypothesis’s posterior mean of $R(0.35)$ computed under general relativity. For $b=0.50$, $\gamma=0.2329$ reproduces the octic mean of 1.0456. The two means can agree at that redshift even though the underlying expansion and growth laws differ. Agreement of full predictive distributions is a separate test.

Among the six redshifts examined, the largest remaining absolute log difference of the two means occurs at $z=2.00$. The growth ratios there, both relative to $z=0.10$, are 0.7126 for the matched effective-gravity response and 0.7502 for the octic background in general relativity. The absolute log gap is 0.0515. The same redshift ranks highest for the other two octic priors. This identifies a complementary target in this family. A forecast of actual joint discriminating power needs the two-bin covariance, uncertainties in the effective response, and gravitational-lensing constraints. [Response results](../verification/results/growth-response.json)

A separate nine-point check compares the smooth-fluid growth solver with the paper’s CAMB Boltzmann solver at $z=0.35$ and $0.10$. It spans three matter fractions and three octic amplitudes, with a 0.06 eV neutrino in CAMB. The largest relative change in the ratio is 0.037%. Numerical agreement under these assumptions leaves the uncertainty in the perturbation law intact. [Boltzmann controls](../verification/results/survey-camb-controls.json)

The interactive film (`public/cosmic-flight.html`; `scripts/fetch_data.py films`) opens with the JWST/MIRI photograph of M74 and the founder’s words, follows the homogeneous model and the DESI acoustic ruler, and follows a prospective growth test through its dependence on gravity. It shows the uncertainty and source attached to each survey distance. [Opening image and credit](https://esawebb.org/images/potm2208a/)

The [proposed two-redshift analysis](GROWTH-VALIDATION-PROTOCOL.md) specifies a contrast that cancels the shared low-redshift normalization and the exact covariance it needs.
