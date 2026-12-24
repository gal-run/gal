# Can clocks and distances determine the sign of present acceleration?

A smooth canonical scalar in flat general relativity can give a decelerating universe today while approaching the accelerating flat cosmological-constant distance curve to any prescribed finite precision. Restricting the expansion history to our homogeneous Octic hypothesis gives a different mathematical conclusion. Within its finite family and for a known present expansion rate, five exact rates at specified redshifts determine the sign. Neither result independently predicts the measured density of dark energy. The former is an existence proof, the latter a conditional measurement design. [Lean statements](lean/MatterClock.lean) · [Primary input values](inputs/matter-clock.json)

## A clock that calibrates expansion

Take two minimally coupled canonical probe scalars with a known nonzero pole-mass-squared difference, a shared kinetic normalization and gradient speed, and the same comoving wave number. Four neighboring volumes give a cross ratio $R_m$ from the determinants of unequal-epoch covariances. For center $x=V/V_b$ and spacing $s_v$, their differential mass contribution to the Schwarzian is $2(m_2^2-m_1^2)/(9x^2H^2)$. The inherited small-spacing expansion of the cross ratio gives
$$
H^2(x)=\lim_{s_v\to0}\frac{(m_2^2-m_1^2)s_v^2}{36x^2(R_{m_2}-R_{m_1})}.
$$
A known splitting in physical units would supply an absolute clock. A simultaneous rescaling of both squared masses and $H^2$ leaves this mass contribution invariant. The four massless reference fields in the published Lorentzian condensate model supply no such splitting. The two added probes and their common coupling are assumptions. Coherent multi-epoch covariances of the same modes are also required. [Earlier covariance construction](TENSOR-INVERSE.md) · [Jercher, Marchetti and Pithis, Physical Review D](https://doi.org/10.1103/PhysRevD.109.066021)

For the two matched effective bounce histories, volume transfer and independent condensate evolution with conformal-time canonical probe variables agreed to $6.7\times10^{-15}$ in matrix entries. At $x=1.6$ the extrapolated squared rates recover 0.85831055 and 0.85087148 with errors below $6.3\times10^{-8}$ in the simulation units. No measurement of these probe fields has been supplied. [Reproduction](python/massive_modes.py) · [Output](results/massive-modes.json) · [Protocol](MATTER-CLOCK-PROTOCOL.md)

## Two exact counterexamples to inference from a single source

Set $s=0.3365$, $y=z/s$, $U=H_0/H$ and $B=y^3(1-y)^4$. Let $J=(1+sy)^3B'/6$, where primes here denote $y$ derivatives. The two fixed models are $U_0=1-0.8z$ and $U_1=U_0-0.09J'$. They have equal $H(0)$ and $H(s)$. The comoving photon integral $\int_0^s U\,dz=0.2912071$ and the leading ultrarelativistic phase integral $\int_0^s U(1+z)^{-2}dz=0.2211552479$ also agree exactly. The first difference integrates to a multiple of $J(1)-J(0)$, the second to a boundary term proportional to $[(1+sy)B'+2sB]_0^1$. Both vanish. The observer's derivative instead gives $q_0=-1-U'(0)$ with the derivative now taken in redshift. Its values are $-0.20$ and $227/3365=+0.0674591$. Two nearby freely falling comoving observers, after subtracting local structure, would measure relative acceleration $\ddot\ell/\ell=-q_0H_0^2$ for infinitesimal physical separation $\ell$ in these backgrounds.

With fixed $\Omega_m=0.30$ define $r=U^{-2}-\Omega_m(1+z)^3$ in present critical density units. A conserved canonical scalar realizes kinetic and potential energies $(1+z)r'/6$ and $r-(1+z)r'/6$. For both models Lean checks polynomial positivity across the whole closed interval. An independent exact-rational Bernstein calculation certifies the bounds. Reconstruction of $V(\phi)$ and forward integration of the original scalar and dust equations in proper time recovers $H/H_0$ to within $3.4\times10^{-10}$. Photon and phase quadrature agree with their analytic expressions to better than $10^{-11}$. In the separate proper-time replay the largest accumulated integral discrepancy was $1.2\times10^{-11}$. [Implementation](python/matter_clock.py) · [Numerical and rational certificates](results/matter-clock.json)

KamLAND measured a solar neutrino squared-mass splitting of $7.58\times10^{-5}$ eV². For the proposed blazar counterpart of IceCube-170922A at $z=0.3365\pm0.001$, and the event's reconstructed 290 TeV energy, the leading coherent phase is $1.936\times10^{13}$ radians for either history. With every other input exact, one radian corresponds to a fractional energy error of $5.17\times10^{-14}$, about 15 eV. The reported 90% energy range, 183 TeV to 4.3 PeV for the specified spectral index, spans $4.67\times10^{12}$ cycles. This event provides no resolved phase. Scalar-probe propagation and the neutrino mass-eigenstate phase are distinct calculations. [KamLAND](https://doi.org/10.1103/PhysRevLett.100.221803) · [IceCube](https://doi.org/10.1126/science.aat1378) · [Paiano et al.](https://doi.org/10.3847/2041-8213/aaad5e)

At $z=0.1791$ the models predict 81.707 and 81.322 km s⁻¹ Mpc⁻¹ for the specified $H_0=70$ km s⁻¹ Mpc⁻¹. The Moresco et al. chronometer result is $75\pm4$ or $81\pm5$ km s⁻¹ Mpc⁻¹ depending on the stellar population calibration, from the same galaxies. For these two fixed models, three-sigma separation would require a total standard error of 0.1284 km s⁻¹ Mpc⁻¹ at that redshift. Alternatively their predicted redshift drifts at $z=0.084125$ differ by 0.01917 cm s⁻¹ over 20 Julian years, giving a three-sigma standard-error target of 0.00639 cm s⁻¹. These targets assume the specified models and all other inputs are exact. [Moresco et al., Table 4](https://doi.org/10.1088/1475-7516/2012/08/006)

## Independent distance data and the width of a hidden transition

The public Pantheon+ STAT+SYS release gives 1,179 noncalibrator light curves (1,065 distinct identifiers) with $0.01< z_{\rm HD}\le0.3365$. We used corrected apparent magnitudes, the heliocentric factor $1+z_{\rm HEL}$, the full selected covariance and one fitted additive offset per model. The fixed accelerating and decelerating examples give $\chi^2=1140.9953$ and 1135.1157 for 1,178 degrees of freedom. Fixed flat $\Lambda$CDM at $\Omega_m=0.30$ gives 1091.4667. The expected separation of the two original histories after removing a common offset is only 0.704 standard deviations. Cholesky whitening and an independent symmetric generalized least-squares solution agree within $1.4\times10^{-12}$ in $\chi^2$. [Preregistered comparison](MATTER-SUPERNOVA-PROTOCOL.md) · [Brout et al.](https://doi.org/10.3847/1538-4357/ac8e04) · [Pinned upstream data](https://github.com/PantheonPlusSH0ES/DataRelease/tree/c447f0fea703fcd0fff57de5000947b5ca81286b) · [Likelihoods](results/matter-clock-pantheon.json)

The superior fit of the cosmological constant motivated a separate calculation. Before evaluating this follow-up we fixed six widths $d$ and the canonical density
$$
r_d(z)=0.70+1.30\,\frac{dz}{d+z},\qquad E^2=H^2/H_0^2=0.30(1+z)^3+r_d(z).
$$
The numerator denotes $d$ times $z$. At every $0< d\le1$, $q_0=+0.10$ while the constant-density limit has $q_0=-0.55$. The scalar kinetic energy is positive for finite $z\ge0$, the potential is at least $29/60$ times the present critical density, and the density excess is bounded by $1.30d$. Consequently at positive redshift
$$
(1+1.30d)^{-1/2}D_\Lambda \le D_d \le D_\Lambda,\qquad
|\mu_d-\mu_\Lambda|\le 2.5\log_{10}(1+1.30d).
$$
These bounds hold in the stated flat, dust-plus-scalar backgrounds. Any finite distance sample with positive-definite covariance and finite precision therefore has arbitrarily small discriminating power for the instantaneous sign if smooth scalar potentials of arbitrarily large curvature are admissible. The limit of the derivatives at the observer differs from the derivative of the limiting history. A distance survey still constrains expansion over the epochs that it samples. [Adaptive protocol](MATTER-TRANSIENT-PROTOCOL.md) · [Six fixed comparisons and velocity-drift forecasts](results/matter-clock-transient.json)

At $d=0.0003$ the maximum measured-sample magnitude shift is 0.000401 mag (all-redshift bound 0.000424 mag). The covariance separation after profiling the magnitude offset is 0.00270 standard deviations. The actual $\Delta\chi^2$ relative to the cosmological constant is $-0.000246$. In this example the switch to deceleration occurred at $z=0.00002613$, 0.365 million years ago. The density reaches half its total excess at a lookback of 4.19 million years. At $d=0.1$ the separation rises to 3.24 standard deviations and the actual $\Delta\chi^2$ is $+1.28$. The widths were fixed without optimizing the likelihood. The narrow example demonstrates how little these distances say about that switch. It provides no evidence that such a switch occurred.

The reconstructed potential supplies a physical test. With a canonically normalized field and reduced Planck units,
$$
V_{,\phi\phi}(0)/H_0^2=4+\frac{1}{10d}-\frac{2}{d^2}.
$$
Lean verifies the chain-rule algebra and the bound $V_{,\phi\phi}/H_0^2\le-1/d^2$ for $d\le0.1$. An independent 60-digit field integration, inversion and five-point numerical derivative verify the curvature for all six widths. At the smallest width its value is $-2.22219\times10^7 H_0^2$, a curvature time of 2.96 million years. This local sign and time do not determine the integrated instability. A perturbation calculation with metric and matter coupled to the scalar, an initial fluctuation spectrum and control of backreaction can test viability. An independent microscopic bound on the force or curvature could impose a minimum duration. [Field-space calculation](python/transient_force.py) · [Measured derivatives in the constructed models](results/transient-force.json)

## A finite experiment for the homogeneous Octic hypothesis

The previously studied homogeneous sextic–octic equation contains only $x^{-4},x^{-3},x^{-2},1,x$ with $x=x_0/(1+z)^3$. An additional standard conserved dust component contributes $(1+z)^3$. With $u=(1+z)^3$, its normalized $E^2$ therefore belongs to the span of $u^{-1},1,u,u^2,u^3,u^4$. No radiation term or higher interaction is included. If the transient belonged to this span on any open redshift interval, subtracting the constant-density background and clearing $u$ would imply the polynomial identity $(d+z)p(z)=1.30d z(1+z)^3$. Evaluation at $z=-d$ rules this out for $0< d< 1$. This polynomial argument uses values at negative redshift only to disprove an identity.

For differences of normalized histories let $P(v)=(1+v)\Delta E^2(1+v)$ with argument $u=1+v$. Then $P$ has degree at most five, $P(0)=0$ for a shared $H_0$ and $\Delta q_0=(3/2)P'(0)$. The exact derivative on six equispaced nodes has coefficients $(-137,300,-300,200,-75,12)/(60h)$, $h=((1+0.3365)^3-1)/5$. At redshifts 0.08505, 0.15852, 0.22369, 0.28258 and 0.33650 the target is an equal independent absolute standard error of 0.00332 on each $H^2/H_0^2$ to resolve a difference of 0.65 in $q_0$ at three standard deviations. Calibration error in $H_0$ or shared rate covariances change the target. Solving the rational Vandermonde system and testing 60 exact polynomials reproduced the analytic weights. This criterion tests a consequence of the finite expansion law. It does not determine its coefficients or supply the vacuum energy. [Finite-family protocol](MATTER-OCTIC-PROTOCOL.md) · [Rate-design weights](results/octic-rate-design.json)

## Reproduction

In the repository's verification Lean project, run the following commands with its pinned Lean and mathlib environment. In the Python environment install NumPy, SciPy, SymPy and mpmath. The archived covariance and scalar columns directly reproduce the recorded likelihoods. To reconstruct them from the upstream collaboration release, run the supernova program with its optional input preparation directory. The upstream filenames, immutable commit, Git object IDs and SHA-256 digests are recorded with the selected data. [Manifest](inputs/matter-clock-pantheon-sources.json) · Selected data and covariance (`verification/inputs/matter-clock-pantheon.npz`; see `OPENING.tsv`)

~~~sh
cd research/imagined-cosmos/verification/lean
lake env lean MatterClock.lean
cd ..
python3 python/matter_clock.py
python3 python/massive_modes.py
python3 python/matter_supernova.py
python3 python/transient_clock.py
python3 python/transient_force.py
python3 python/octic_clock.py
~~~

The Lean file exposes 39 theorem dependency reports. The positivity and integral arguments cover continuous intervals. The source association, canonical action, background composition, observational covariance and finite Octic truncation are physical or statistical inputs. Both today's energy density and $H_0$ were supplied independently of each shape comparison and were never derived from the mechanism. Euclid and DESI holdouts remain reserved.

A subsequent perturbation calculation puts the homogeneity assumption to a physical test. Known matter fluctuations generate finite scalar-clock offsets and a growing pressure response as the transition shortens. In the narrow model the simultaneous local sign can vary across large regions even while the accessible late microwave signal is tiny. [The clock, nonlinear patches and the light cone](TRANSIENT-RESPONSE.md)
