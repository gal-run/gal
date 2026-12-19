# Does replicated QCD predict a robust cosmic energy?

The previous chapter identified a leading-order 121-copy QCD vacuum-energy modulation close to the cosmological density. Two independent tests change its interpretation. The published first correction is larger than the leading term in this observable by a factor of 17.1. A spacetime that can cancel a common vacuum shift and accelerate during an exactly repeated closed cycle also fits original Pantheon supernova distances. Its best supernova fit cannot receive cosmologically redshifted light from a galaxy that ALMA has observed. The absolute acceleration scale remains undetermined.

## Microscopic input and decision

We fixed the [primary protocol](CHIRAL-VACUUM-PROTOCOL.md) and particle inputs (not in this repository; see README) before inspecting the new harmonics. Our target is the signed extreme-to-extreme difference at fixed integer $N$, with the arbitrary angular zero mode eliminated. The earlier [axion comparison](AXION-QUOTIENT.md) used $\chi^{1/4}=75.6$ MeV to normalize its leading result. Here both orders use the same physical $m_\pi=134.98$ MeV and $f_\pi=92.2$ MeV. We retain the earlier quark mass ratio $z=m_u/m_d=0.4529$ and the same reference density $2.5159464\times10^{-11}$ eV$^4$. The latter converts results to a familiar dimensionless unit. It supplies no coefficient in the potential. The prior $N=120,121$ benchmarks and their original selection are retained. The number of copies has no independent experimental determination. The QCD vacuum is computed at zero temperature.

The $\ell_7$ inputs are the indirect $0.007(4)$ value in the 2016 calculation, the independent twisted-mass lattice result $0.0025(14)$ and the published continuum staggered determination $0.00279(61)$. We checked the published revision against the authors' first public version, which had given a different value. The indicated variation of the last input describes one quoted error only. Omitted chiral orders dominate the targeted harmonic. [Chiral potential, Eq. 29](https://doi.org/10.1007/JHEP01(2016)034) · [Twisted-mass lattice](https://doi.org/10.1103/PhysRevD.104.074513) · [Published staggered lattice](https://doi.org/10.1103/8sy5-f78d) · [Quark-mass ratios](https://doi.org/10.1103/PhysRevD.99.034503) · [Replicated axion](https://doi.org/10.1007/JHEP05(2021)184)

## Why the high harmonic changes

Write the single-copy angular potential as $V_0+\sum_{n\ge1}a_n\cos(n\theta)$ and put $d=(1-z)/(1+z)$. For $n\ge2$, expansion of the complete physical two-flavour potential at next-to-leading order gives

$$a_n=\left(1-\frac{2m_\pi^2}{f_\pi^2}T\right)a_n^{\rm LO}
       +2m_\pi^4 d\,\ell_7(-z)^n+
       \frac{3m_\pi^4}{64\pi^2}\frac{(-z)^n}{(1+z)^2}
       \left[\frac{1}{n(n-1)}-\frac{z^2}{n(n+1)}\right],$$

where $T=(4\bar\ell_4-\bar\ell_3)/(64\pi^2)-d^2\ell_7$. The leading coefficient comes from the binomial expansion of $\sqrt{1+2z\cos\theta+z^2}$. The rational isospin term has a Fourier tail proportional to $(-z)^n$. The logarithm follows by multiplying the elementary series for $\log|1+z e^{i\theta}|^2$ by its quadratic argument and shifting adjacent mode indices. The first term also retains the finite renormalization of the leading square root. The direct implementation uses the printed scale-dependent constants and chiral logarithm. It reproduces the susceptibility at zero angle and is independent of the renormalization scale at the tested angles.

The pole-to-leading ratio grows as $2\sqrt{\pi}(m_\pi/f_\pi)^2\ell_7\sqrt d\, n^{3/2}$. The numerical prefactor is 0.01301. The ratio divided by its asymptote is 0.9953 at $n=120$. The signed replicated width keeps the odd multiples of $N$ and its curvature keeps all multiples weighted by the squared frequency. Direct sums at 135 and 167 decimal digits, 50-mode comparisons, and a 512-angle Fourier projection agree. Truncation of the replicated potential's *harmonic sum* is tiny here. Truncation of its *chiral expansion* is decisive.

| Target | Leading width / observed density | Width through first correction / observed density |
| --- | ---: | ---: |
| $N=120$ | 2.053 | 36.818 |
| $N=121$ | 0.926 | 16.803 |

The ordinary one-copy width changes by −3.52%. The predefined ordering test fails at $N=20$ for the published central value. The $N=121$ next-order result ranges from 13.31 to 20.29 times the reference density as this single coupling moves one quoted standard error. The earlier lattice central value gives 15.14. The apparent resemblance of a leading coefficient to the observed density cannot serve as a controlled prediction.

## A test with a dynamical strange-quark phase

At three-flavour tree level the aligned potential is the stationary value of $-\sum_i B_0 F_0^2 m_i\cos\phi_i$ subject to $\sum_i\phi_i=\theta$. We normalize the light sector to the same leading pion inputs. Let $r=m_s/m_d$ and $j=m_i\sin\phi_i/m_d$. Continuing the stationary solution along $\Re\theta=\pi$ gives the candidate fold at the stationary point of

$$b(j)=\operatorname{asinh}(j/z)-\operatorname{asinh}(j)-\operatorname{asinh}(j/r).$$

The three-flavour tree theory uses the independent strange-to-average-light ratio 27.4. In a separate comparator we match only the two-flavour $\ell_7$ term by taking $r=f_\pi^2(1+z)/(8m_\pi^2\ell_7)$. This variant demonstrates the effect of retaining a heavy phase at the same leading pole strength. Other three-flavour couplings and loops remain open in both calculations. [Aligned three-flavour potential](https://doi.org/10.1007/JHEP05(2020)001)

| Three-flavour calculation | Fold height | $N=121$ width / observed density |
| --- | ---: | ---: |
| Measured mass ratio at tree level | 0.64780 | 1,710,718 |
| Heavy mass adjusted to the measured $\ell_7$ | 0.68211 | 35,007 |

The two-flavour leading branch height is $-\log z=0.79208$. The locations of these folds and the measured asymptotic spectral slopes are consistent. Establishing that a fold is the nearest singularity of full QCD would require more input. Fourier projection after changing to the up-quark phase agrees with a separately minimized real-angle potential in the cyclic sum. The quadrature comparison uses 768 and 1,024 nodes at 135 digits, over harmonics 5 through 190.

## The zero mode and a complete history

With reduced Planck mass $M$, the local four-form theory gives
$M^2G_{\mu\nu}=T_{\mu\nu}-(\langle T\rangle/4+\Delta)g_{\mu\nu}$.
A microscopic shift of the matter energy cancels between its stress tensor and the historic trace, at fixed gravitational flux ratio. The residual $\Delta$ is boundary data. Freely falling neighbours measure $\ddot\ell/\ell=\ddot a/a$ for a small comoving separation in FLRW. Shifting the ordinary GR vacuum density by $C$ changes that acceleration by $C/(3M^2)$ at otherwise identical matter density and pressure. Sequestering drops the common shift. Distinguishing the two responses requires a physical way to fix or compare the residual. [Four-form theory](https://doi.org/10.1103/PhysRevLett.116.051302)

For the Octic fluid $\rho=C-Ba^3$, $p=-C+2Ba^3$, the observable is $3M^2\ddot a/a=7B\langle a^3\rangle/4-5Ba^3/2+\Delta$. For $B>0$ and $a^3$ at the maximum of the averaging interval, zero residual gives a nonpositive answer. The explicit flat history $a^3=(R/B)\operatorname{sech}^2(\sqrt{3R}(t-t_b)/(2M))$ has an exact volume average $2R/(3B)$ and requires $\Delta=-R/6$. Integrating $a^3\,{}^{(4)}R=6[(a^2\dot a)'-a\dot a^2+ka]$ also excludes nontrivial flat periodic motion with vanishing boundary term at $\Delta=0$. For an oscillating scalar, integration of $(a^3\phi\dot\phi)'=a^3(\dot\phi^2-\phi V')$ exposes the boundary and the potential-shape assumption. A settled well with $\phi V'\le\kappa(V-V_{\min})$, $\kappa< 4$, and positive historic excess has a negative settled trace contribution when the boundary vanishes. A cosine well obeys $\phi V'\le2(V-V_{\min})$ in a normalized angle over a single well.

With $k=+1$ the smooth solution $a=a_0(1+e\cos s)$, $s=\omega t$, obeys the zero-average condition at $a_0\omega e=\sqrt2$. For $2/3< e< 1$ the canonical field winds, with $d\phi/ds=Me\sqrt{3+2\cos s/e}/(1+e\cos s)$ and
$V=(M/a_0)^2(6-6u^2-2u/e)/(1+eu)^2$ where $u=\cos s$. The extrema are at $u=\pm1$. Their absolute canonical curvature ratio is $N(e)/D(e)$, where
$N=(3e+1)(2e+1)(1-e)(3e-2)$ and $D=(3e-1)(2e-1)(1+e)(3e+2)$. The polynomial identity $D-9N=20(3e^2-e-1)^2$ with $D>0$ proves the sharp maximum $1/9$ at $(1+\sqrt{13})/6$. A single cosine has equal absolute curvatures. Neither shifting the potential nor rescaling its amplitude or canonical field period changes the ratio. A noncanonical kinetic term or an alternative spacetime history can alter this conclusion. We integrated Friedmann acceleration and the Klein–Gordon equation independently of the reconstruction. The retained free $a_0$ fixes both the duration and the energy scale.

## Two different skies with the same supernova distances

The [distance protocol](CHIRAL-DISTANCE-PROTOCOL.md) fixes the first expanding light path, including the closed-space sine, a free absolute-magnitude intercept and the full original Pantheon covariance. We use the archived release's heliocentric factor and CMB redshift. There are 1,048 objects between $z=0.01012$ and 2.26. The closed fit gives $\chi^2=1026.652$ with $e=0.898213,\,u_0=-0.576023$. Flat matter plus $\Lambda$ gives 1026.862 with $\Omega_m=0.29814$. They have different numbers of parameters. Fitting at $z< 0.6$ on 886 objects and conditioning the remaining 162 on the training residual gives 123.883 versus 123.601. The project previously used this public survey. Its role here is a new fit to the specified geometry. [Pantheon release and analysis](https://doi.org/10.3847/1538-4357/aab9bb)

The [external protocol](CHIRAL-EXTERNAL-PROTOCOL.md) was set after that fit and before evaluating the redshift ceiling and acoustic grid. An emitter in any repeated cycle obeys $1+z\le(1+eu_0)/(1-e)$. The supernova-optimum ceiling $z=3.74135$ excludes the oxygen line at $z=14.1793\pm0.0007$ under the cosmological redshift law. Requiring only $z_{\max}\ge14.1772$ permits a fit at $e=0.96957$, $u_0=-0.55503$ and $\chi^2=1034.358$. The family survives the redshift requirement by itself. [ALMA spectroscopy](https://doi.org/10.3847/1538-4357/adbf1b)

For $F=D_M/D_H$ the sound horizon divides out. On this branch $F=\sqrt2(1+z)\sqrt{1-u_{\rm em}^2}\sin\chi$. If $z\ge1$, then $(1+z)u_{\rm em}=u_0-z/e\le1-z$ and $F^2\le8z$. For the actual release at $z=2.334$ we profile one free positive acoustic ruler in the original SDSS/eBOSS Lyman-alpha **autocorrelation** likelihood. Bilinear interpolation in $-2\log L$ makes it quadratic on each segment of the predicted ray. We minimize on all segments and cross-check with a 20,001-point scan. The grid peak $(D_M/r_d,D_H/r_d)=(37.7634,8.9171)$ gives $F=4.235$. The finite table covers rays between 3.03864 and 6.83695. The frozen supernova fit predicts 1.43983. The galaxy-compatible refit predicts 2.11991. Maximizing on the $\Delta\chi^2_{\rm SN}\le25$ region subject to the galaxy constraint gives 2.58599 in a 25-start numerical search, with its optimum at the singular $e\to1$ boundary understood as a limit. Thus the region that fits the supernovae lies off the published grid. [SDSS/eBOSS analysis](https://doi.org/10.3847/1538-4357/abb085) · [Survey likelihood release](https://svn.sdss.org/public/data/eboss/DR16cosmo/tags/v1_0_0/likelihoods/BAO-only/)

Restricted to the tabulated rays, the best joint cycle objective approaches 1400.17 at both a grid corner and $e\to1$. The flat value is 1027.97. Their difference of 372.20 applies **only inside the supplied grid**. Its truncation prevents a global likelihood ratio or a calibrated exclusion significance from this release. The published combined auto/cross error bars serve solely as a separate sensitivity diagnostic. The combination is never counted with the autocorrelation table. The interpretation assumes isotropic acoustic physics, the released compressed likelihood, the first pre-caustic path and standard redshifting. No reserved Euclid or DESI observations enter.

## What calculation would reverse this result?

A controlled nonperturbative determination of the single-sector $n=121$ coefficient and its error could restore the microscopic coincidence. Since the leading signed width is $2N a_N$ up to tiny higher harmonics in the models tested, one cosmic density corresponds to $|a_{121}|=1.04\times10^{-13}$ eV$^4$. Testing it to 10% requires absolute uncertainty of about $1.04\times10^{-14}$ eV$^4$ in this coefficient, with higher transmitted harmonics bounded. A real-angle fit that only determines the susceptibility cannot supply that precision. A determination of the width would still need a mechanism fixing the additive gravitational residual and the state occupied today. For the cyclic geometry, a released acoustic likelihood extending toward $F=2.1$–2.6 would permit a global comparison. A modified cycle is a new hypothesis and would need its own prospective predictions.

An exact periodic return to the same complete observable state carries no cycle counter. To assign a specific count one must predict an initial calibration, a transfer of information across cycles and a present observable. An illustrative memory with gain 0.9 per cycle retains only $0.9^{83}$ of a unit difference after 83 steps. Distinguishing adjacent levels with disjoint symmetric errors would need absolute precision better than half that separation. This construction tests identifiability and supplies no measured count.

The [formal statements](lean/ChiralVacuum.lean) certify the algebra, calculus and conditional inequalities. The [byte-for-byte replay](results/chiral-replay.json) and [source audit](results/chiral-sources.json) document separate numerical checks and evidence provenance. Independent external replication and an input-free prediction of the absolute dark-energy density remain open.

## Reproduction

From the project's verification directory, use the package versions in [the environment record](results/chiral-environment.json). With single-threaded BLAS, run the following commands. The replay needs the five archived numerical outputs so that its separate processes can compare them to the recomputation. The observational code reads the pinned original Pantheon covariance from the earlier study and the archived SDSS/eBOSS grid from this study. The paper-source audit uses the authors' copies and checksums recorded alongside the published identifiers.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 python/chiral_replay.py
(cd lean && lake env lean ChiralVacuum.lean)
python3 python/chiral_figures.py ../whitepaper/figures/chiral-mode.png
```

The [hot-bounce and entropy tests](HOT-BOUNCE.md) extend the cyclic model test to a general focusing inequality and examine whether an entropy law can select the cosmological constant.
