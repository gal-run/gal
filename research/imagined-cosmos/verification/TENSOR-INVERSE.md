# Which expansion history can a gravitational wave distinguish?

Two universes demonstrate a failure of uniqueness if their measured quantities coincide exactly. A continuum is needed to learn which conclusions survive changes of the interaction. We give both results for the effective bounce model. Positive higher interactions impose a direction on the change in expansion. A four-epoch strain statistic can recover $H^2/c_T^2$ for an arbitrary smooth background. If the tensor sector is free, a functional degeneracy preserves every tensor measurement at fixed volume. A material clock distinguishes an explicit pair with a relative target precision of 0.157% in the assumed model units. Our calculation gives no independently normalized prediction of today's acceleration. [Original protocol](TENSOR-INVERSE-PROTOCOL.md) · [Lean proofs](lean/TensorInverse.lean) · Test inputs (not in this repository; see README)

## Higher interactions and exact counterexamples

Work on the common expanding branch with $x=V/V_b=a^3$ and $a_b=1$. Inherit the positive mass and clock terms $A(x^{-2}-x^{-3})+B(x^{-3}-x^{-4})$ and the interactions $C(1-x^{-3})-D(x-x^{-3})$. Consider additional local terms of even degree $2n+6$, $n\ge 2$, contributing $-e_n(x^n-x^{-3})$ per term. Refitting $C$ by $-e_n(n-1)(n+3)/3$ and $D$ by $-e_n n(n+3)/4$ holds both $F'(1)$ and $F''(1)$ fixed for $F=H^2$. These are the two calibrated homogeneous curvature measurements with the proper clock and lower constants fixed. The residual is $-\sum_n e_n K_n(x)$, where
$$
K_n=x^n-\frac{n(n+3)}4 x+\frac{(n-1)(n+3)}3-\frac{n(n-1)}{12x^3}.
$$

In the integer index, $\Delta^3 K_n=x^n(x-1)^3$, $K_0=K_1=0$, and $K_2=(x-1)^3(6x^2+3x+1)/(6x^3)>0$ for $x>1$. Successive summation proves $K_n>0$ for every $n\ge2$. Every finite nonnegative mixture therefore decreases $F$ wherever both solutions expand, strictly if any coefficient is positive. Stability of the highest interaction alone permits lower coefficients of either sign. With $(e_2,e_3)=(-141,31)\epsilon$ the two bounce curvatures and $F(2)$ all agree with the reference. For $\epsilon=10^{-4}$, $F(1.6)=0.8585336344$ versus $0.8583105469$. The alternative remains on the regular expanding branch in the tested interval. These statements apply to the specified effective local potential. Unconstrained higher derivatives of spacetime or nonlocal operators need their own dynamics. [Underlying matched-bounce models](BOUNCE-MIXTURE.md) · [Effective condensate dynamics](https://doi.org/10.1088/1361-6382/adecdb)

## The measured statistic

Assume flat FLRW, a smooth matter-defined volume coordinate, freely propagating linear tensor modes, negligible anisotropic stress, and a local two-derivative dispersionless tensor action proportional to $\int dt\,a^3 q_T[\dot h^2-c_T^2 k^2 h^2/a^2]$. A microscopic derivation of this action for this bounce is still required. Per real mode define $p=q_T a^3\dot h$ and $H>0$. With primes denoting volume derivatives, the canonical system is
$$
h'=\frac{p}{3x^2H q_T}, \qquad p'=-\frac{q_Tc_T^2 k^2 a}{3x H}\,h .
$$
Its transfer has unit determinant since the generator is traceless. A single-epoch final covariance $\Sigma_f$ admits the positive initial covariance $M^{-1}\Sigma_f M^{-T}$ for every nonsingular transfer $M$. A unit-determinant transfer preserves the determinant and thus the single-mode uncertainty area. An arbitrary positive covariance per wave number need not arise from a specified local quantum vacuum or satisfy a global backreaction bound. Such additional input would reduce the freedom. [Tensor-action derivation](https://doi.org/10.1103/PhysRevD.91.103506) · [Retarded propagation in flat FLRW](https://doi.org/10.1103/PhysRevD.92.124038)

At fixed $k$, let $v_i$ be the strain row of the transfer to epoch $i$ and $g_i$ the detector gain. The measured covariance is $C_{ij}=g_i g_j v_i\Sigma v_j^T$. Its two-epoch determinant $D_{ij}=C_{ii}C_{jj}-C_{ij}^2$ equals $g_i^2g_j^2\det(\Sigma)\det(v_i,v_j)^2$. With a nonsingular covariance, nonzero gains and nonvanishing denominator, the following is independent of the source amplitudes, correlation and all four gains:
$$
R_k=\sqrt{\frac{D_{12}D_{34}}{D_{13}D_{24}}}
=\left|\frac{\det(v_1,v_2)\det(v_3,v_4)}
{\det(v_1,v_3)\det(v_2,v_4)}\right|.
$$
A classical rank-one source gives vanishing areas. Phase-consistent, unequal-epoch covariances of the same spatial modes are required. Independent power spectra at four redshifts do not specify those covariances. Additive noise, mode mixing, projection and mismatched windows also require their own model.

In a chart write $z=f/g$ for independent mode solutions. The wedge-product expression equals the absolute cross ratio of their four $z$ values. The strain equation is $h''+P h'+k^2 B h=0$, with $P=2/x+F'/(2F)+q_T'/q_T$ and $B=c_T^2/(9x^{8/3}F)$. The underlying ODE gives the Schwarzian derivative $S(z)=z'''/z'-(3/2)(z''/z')^2=2k^2B-P'-P^2/2$. For symmetric screens $x+(-3,-1,1,3)s/2$ on a regular local chart the cross ratio is positive and $R_k=1/4+s^2 S(z)/8+O(s^4)$ for sufficiently smooth solutions. The signed four-point polynomial identity and the differential identity are checked in Lean. The Taylor remainder estimate uses smoothness through at least five derivatives. Subtracting two frequencies removes the common part:
$$
\lim_{s\to0}\frac{R_{k_2}-R_{k_1}}{s^2}=\frac{(k_2^2-k_1^2)c_T^2}{36x^{8/3}F}.
$$
The observable measures a dimensionless ratio until the spatial wavelength and elapsed-time units are calibrated. This is an application of the classical projective formulation of a second-order equation. [NIST differential-equation identities](https://dlmf.nist.gov/1.13)

## A rival at every wavelength

Choose any smooth $\lambda(x)>0$. Set $(H,c_T,q_T)\mapsto(\lambda H,\lambda c_T,q_T/\lambda)$. Both entries of the first-order generator are identical pointwise. Uniqueness of the linear initial-value problem then gives the same full transfer at every wavelength and every volume, even with a fixed source. We also integrated a compensated rival independently of the uncompensated matrices. Across 101 volumes the largest elementwise difference was below $2\times10^{-15}$. The tensor kinetic term stays positive and the speed real. A full generally covariant scalar and matter completion with independent observational constraints is outside this construction. Frame transformations that trade tensor propagation speed and effective Planck mass for expansion variables have a published precedent. [Creminelli et al., *Physical Review Letters*](https://doi.org/10.1103/PhysRevLett.113.231301)

A comoving freely falling matter clock reads $dt/dx=(3xH)^{-1}$. Over $1.2\le x\le 2$, the reference model requires $0.190518692$ time units, and its matched $e_2=0.04$ rival $0.191417960$. With two exact templates, the difference sets a three-standard-deviation target of $\sigma_{\Delta t}< 0.000299756$ time units, or 0.15734% of the reference duration. Conformal travel distances for unit-speed waves are $0.165279909$ and $0.166028141$ comoving length units. Integrating the original scalar-clock equations and direct quadrature agree within $5\times10^{-15}$ on all four backgrounds. The matter clock, association of both volume surfaces and the unit conversion are physical requirements. The signed higher-order pair that agrees at doubled volume has a different elapsed time as well. [Timing protocol](TENSOR-CLOCK-PROTOCOL.md) · [Reproducible clock and wavefront calculation](python/tensor_clock.py) · [Timing results](results/tensor-clock.json)

## Numerical conditioning and a real likelihood

Two independent implementations propagate the wave. The first uses strain and momentum with $\sqrt{x-1}$ as an integration variable. The second evolves the condensate radius in scalar time and the canonical tensor $u=ah$ in conformal time, using $u''+[k^2-a''/a]u=0$ for $q_T=c_T=1$. Across the preregistered cases and screens the maximum matrix discrepancy is below $2\times10^{-13}$. Step extrapolation from $s=0.02$ and $0.01$ reconstructs $F(1.6)$ with absolute error below $7\times10^{-8}$ for all four histories. These are synthetic tests of the equation and input assumptions. [Solvers](python/tensor_inverse.py) · [Numerical results](results/tensor-inverse.json)

At $s=0.04$ and $k=(1,3)$ the observable $R_3-R_1$ is $0.0001185643$ for $e_2=0$, and $0.0001196085$ for $e_2=0.04$. The uncertainty in the contrast must be below $3.48\times10^{-7}$ for three-standard-deviation separation of these fixed means. Independent and equally precise $R_k$ estimates would each require $\sigma_R< 2.46\times10^{-7}$. This ideal requirement excludes uncertainty in the model and assumes known $c_T$. Independent additive noise of rms $10^{-4}$ of each screen's signal rms, left in the covariance, changes the reference finite-spacing reconstruction from $0.8563$ to $-0.9547$. The noiseless cancellation of multiplicative gains does not control noise in nearly singular covariance determinants.

For an observed tensor likelihood we use the official BK18 foreground-marginalized $r$ curve from BICEP/Keck, Planck and WMAP sky maps. In model units a representative transfer can be verified numerically at two $k$. Analytically the initial covariance can be chosen mode by mode so the full primordial spectrum and common downstream template coincide. The resulting relative likelihood agrees at all 100 published grid points to below $10^{-14}$. This equality is predicted by free initial conditions. Integrating the rounded public curve with uniform prior for $r\ge 0$ gives a 95% point of 0.03668. The collaboration quotes $r_{0.05}< 0.036$ from its own analysis. No bounce model in this calculation independently predicts $r$, and the likelihood has no four-epoch covariance input. No Euclid or DESI sample was accessed. [BICEP/Keck primary paper](https://doi.org/10.1103/PhysRevLett.127.151301) · [NASA data release](https://lambda.gsfc.nasa.gov/product/bicepkeck/bicep2k_r_likelihood21_get.html) · [External-data protocol](TENSOR-BK18-PROTOCOL.md) · [Likelihood replay](python/tensor_bk18.py) · [Observed-data outputs](results/tensor-bk18.json)

### A separate photon measurement

Carpet-3 reconstructed a photon-like air shower with energy $300^{+43}_{-38}$ TeV and a chance direction-and-time coincidence probability of about $0.009$ for GRB 221009A in its analysis. This probability concerns source association. It cannot be interpreted as the probability that known physics is wrong. If the photon originated at the burst, standard photon-photon pair production on cosmic backgrounds makes its survival difficult to explain. Galanti and Roncadelli find that particular Lorentz-violating photon dispersion models can account for the transparency. Hossenfelder's video links to that analysis. Neither the photon dispersion coefficient, the tensor kinetic term through the bounce, nor the dark-energy scale has been tied to the others by the Octic action. A quantitative relationship derived independently would be needed to use the event in our likelihood. [Detector paper](https://doi.org/10.1103/PhysRevD.111.102005) · [Interpretation in *Physical Review Letters*](https://doi.org/10.1103/zjh2-mc47) · [Original post](https://x.com/skdh/status/2126358180620124306)

## Reproduction

From the project directory, the following commands use the pinned Lean project and the Python scientific environment. The BK18 table is archived with its original header and a checked SHA-256. The two independent integrators, clock quadrature, full-rank covariance reconstruction, signed higher-interaction rival, additive-noise control and visualized data release have separate checks. An external team's independent reproduction remains open.

~~~sh
(cd verification/lean && lake env lean TensorInverse.lean)
python verification/python/tensor_inverse.py
python verification/python/tensor_clock.py
python verification/python/tensor_bk18.py
python verification/python/tensor_inverse_figure.py whitepaper/figures/tensor-inverse.png
~~~

Two calibrated probe masses recover the local expansion rate under a common action. A separate cosmic-phase calculation and a covariance test on 1,179 supernova light curves establish how little a single path or a finite distance survey can say about instantaneous acceleration for a sufficiently brief scalar transition. [Matter clocks and the sign of acceleration](MATTER-CLOCK.md)
