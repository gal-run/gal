# Can a rapid acceleration reversal remain synchronized?

The preceding canonical scalar construction gives arbitrarily small distance residuals while changing the sign of present acceleration in a homogeneous universe. Adding standard primordial matter fluctuations changes the physical interpretation. The scalar's clock displacement relative to free-falling matter stays bounded on a finite interval, while its pressure response can grow inversely with the duration of the transition. For the narrowest previously tested model the scatter in the local, simultaneous acceleration exceeds its homogeneous value on a 100 $h^{-1}$ Mpc Gaussian scale. A late light-cone calculation gives a negligible microwave signal from those same modes. This model is a rival constructed in general relativity and lies outside the finite homogeneous Octic law. [Original construction](MATTER-CLOCK.md) · [Frozen perturbation protocol](TRANSIENT-RESPONSE-PROTOCOL.md) · [Formal statements](lean/TransientResponse.lean)

## Gravity and the relative scalar clock

Use $c=M_{\rm Pl}=H_0=1$, pressureless dust, flat FLRW, a minimally coupled canonical field and zero anisotropic stress. Set $A=1+z$, $a=1/A$, $M=0.30$, $B=1.30$ and $r=0.70+Bdz/(d+z)$ in present critical-density units. Then $H^2=M A^3+r$, $\rho_m=3M A^3$, and our field orientation gives $f=\dot\phi=-\sqrt{BA}\,d/(d+z)$. Dots denote dust proper time on the background. Write $D=\delta_m$, $X=\delta\phi$ in the comoving synchronous gauge and $K=k/a$. The traced Einstein equation and scalar equation give
$$
\ddot D+2H\dot D=\rho_m D/2+2f\dot X-V_{,\phi}X,\qquad
\ddot X+3H\dot X+(K^2+V_{,\phi\phi})X=f\dot D .
$$
These use the linear relativistic equations in both the long-wavelength and subhorizon regimes. The scalar's background velocity never vanishes for finite positive width. [Ma and Bertschinger](https://doi.org/10.1086/176550) · [Caldwell, Dave and Steinhardt](https://doi.org/10.1103/PhysRevLett.80.1582)

Define $T=X/f$, $Z=\dot T$, $J=\dot D-3f^2T/2$. Differentiating the background Klein–Gordon equation cancels the term $V_{,\phi\phi}$ in the relative-clock equation. The exact linear system becomes
$$
\dot D=J+3f^2T/2,\qquad
\dot J=-2HJ+(\rho_m D+f^2 Z)/2,\qquad
\dot T=Z,\qquad
\dot Z=J-\omega^2 T-\Gamma Z ,
$$
with $\omega^2=K^2+3\rho_m/2$ and $\Gamma=3H+2\dot f/f=2H[1+A/(d+z)]$. Both are positive. In the absence of the drive $J$, the energy $(Z^2+\omega^2 T^2)/2$ decreases on the expanding branch. For the coupled system set $E=(D^2+J^2+Z^2+\omega^2T^2)/2$. Here $\omega^2\ge1$, $f^2\le B$ and $\rho_m\le R=3M(1+z_i)^3$ for $0\le z\le z_i$, $0< d\le1$. Differentiating gives
$$
\dot E=(1+\rho_m/2)DJ+(3/2)f^2 DT+(1+f^2/2)JZ-2H J^2-\Gamma Z^2+\dot\omega^2 T^2/2.
$$
Each cross product is bounded above by $E$, and $\dot\omega^2\le0$. Thus $E(t)\le E_i\exp[(2+R/2+2B)(t-t_i)]$ independent of $d$ for bounded initial energy, fixed wave number and a finite interval. The bound is deliberately conservative. It excludes divergent growth of these linear state variables as the width shrinks under its stated initial conditions. It does not bound every observable or establish nonlinear stability.

In the dust frame,
$$
\delta\rho_\phi=f^2(Z-3HT),\quad \delta p_\phi=f^2(Z+\Gamma T),\quad
\delta q=\frac{\rho_m D+\delta\rho_\phi+3\delta p_\phi}{6H^2}
           +\frac{2q\dot D}{3H}.
$$
The last equation is the linear expansion of the timelike Raychaudhuri equation for conserved geodesic dust at the same proper age. Shear squared starts at second order. At $z=0$ the singular term in $\delta q$ is $BT/d$. Thus a finite clock shift can give a large pressure and acceleration perturbation as the transition shortens. The comoving Poisson numerator instead reduces to $\rho_mD+f^2Z$.

For any fixed positive redshift the regular clock system approaches a driven linear equation on the Lambda background as $d\to0^+$. At the observer its damping has a singular limit. The uniform finite-time energy bound controls $|dT/dz|$ on the whole compact interval. Convergence of the regular ODE away from zero plus this common endpoint bound give convergence of $T(0)$. Lean proves this endpoint argument conditional on the interior convergence and Lipschitz hypotheses. The limiting test clock has a finite value despite the absence of a material field in the exact cosmological-constant theory. For the CMB-normalized spectrum, $d\,{\rm rms}(\delta q)$ tends numerically to $3.5537\times10^{-5}$ at 100 $h^{-1}$ Mpc. Finite-width integration at $d=3\times10^{-6}$ gives $3.5544\times10^{-5}$. The response eventually invalidates perturbative extrapolation of the pressure. [Limit calculation](python/clock_limit.py) · [Results and threshold crossings](results/transient-clock-limit.json)

## Independent gauge, exact short-time propagation and nonlinear control

A second implementation uses redshift as the independent variable and solves directly for the Newtonian potential $\Phi$, Newtonian-gauge field and velocity, dust density and dust velocity potential $T_m$ with $\dot T_m=\Phi$. It reconstructs $V_{,\phi\phi}$ by differentiating $V(z)$ and $\phi(z)$, independently of the synchronous implementation's differentiated field velocity. We map the two complete solutions into the dust frame and monitor the comoving Hamiltonian constraint. Across 28 long-mode runs the largest trajectory or constraint discrepancy on the specified component scales is $2.47\times10^{-9}$. The long-mode initial state uses the growing dust solution and the leading forced scalar term. In the high-redshift dust limit $f\propto a^{1/2}$, $V_{,\phi\phi}/H^2\to7/2$ and the regular large-scale particular solution is $X=(f/H)D/17$. We also included the leading subhorizon correction at the starting epoch. Moving the start from $z=30$ to 60 changes the narrow-model present $\delta q$ for $k/H_0=1,3$ by about $3\times10^{-5}$ fractionally. No independent primordial field-isocurvature amplitude was assigned. [Two gauges](python/transient_response.py) · [All runs](results/transient-response.json)

Set $\xi=z/d$, $s=1+\xi$, and hold $\kappa=kd$ fixed. The scalar's limiting equation in the short interval is $X_{ss}+(\kappa^2-2/s^2)X=0$ for a bounded drive scaled out of this equation. The exact coefficient limit, its oscillator factorization and the zero-wave-number solution are checked in Lean. At $\kappa=0$ the two independent functions are $s^2$ and $s^{-1}$. With $X(11)=1$, $X_s(11)=0$, the final gain is $1/(3\cdot11^2)+22/3=7.33609$. At $d=0.0003$ the full coupled system with $k/H_0=1$ gives 7.33270. We also checked finite $\kappa=0.3,1,3$ and numerically integrated the limiting equation independently. At the same width a separate, fully nonlinear homogeneous patch, initialized with an independent scalar displacement and its Friedmann curvature fixed to preserve the initial expansion, reaches $q=0$ for an initial displacement $4.0565\times10^{-6}M_{\rm Pl}$. The corresponding linear threshold is $3.5903\times10^{-6}M_{\rm Pl}$. These are physical initial-condition tests. [Short-time and nonlinear calculation](python/transient_layer.py) · [Outputs](results/transient-layer.json)

## Spatial statistics and growth data

To propagate ordinary adiabatic fluctuations we used an independent CAMB matter spectrum at $z=30$ with $\ln(10^{10} A_s)=3.044$, $n_s=0.9649$, pivot 0.05 Mpc⁻¹, $h=0.70$, $\Omega_m=0.30$, $\Omega_b h^2=0.02237$ and massless neutrinos. The primordial parameters are from the Planck TT,TE,EE+lowE+lensing reference fit. The background matter fraction and Hubble rate belong to our fixed example. This is a conditional transfer calculation, without a refit of the CMB. Recombination and radiation enter the CAMB spectrum, while the late ODE assumes dust plus a scalar. The independent CAMB-to-dust growth ratio from $z=30$ to today lies between 0.9945 and 0.9952 for $0.01< k< 0.2\,h\,{\rm Mpc}^{-1}$. [Planck parameters](https://doi.org/10.1051/0004-6361/201833910) · [CAMB](https://doi.org/10.1086/309179) · [Archived linear spectrum](inputs/transient-camb-spectrum.npz)

For a Gaussian comoving radius $R$ we integrate the mode variance with power window $\exp[-(kR)^2]$. At $d=0.0003$ the following values refer to one common dust proper age. The matter density perturbation at 100 $h^{-1}$ Mpc has rms 0.0227. The scalar-pressure and density contribution to $\delta q$ there has rms 0.1185. Coarsening the sampled wave-number grid by two changes the total rms by at most 0.50% across the tested radii and widths. [Spatial protocol](TRANSIENT-SPATIAL-PROTOCOL.md) · [Power integrals](results/transient-spatial.json)

| Gaussian radius in $h^{-1}$ Mpc | rms relative clock offset in Myr | rms local $\delta q$ | Width where rms reaches $q_0=0.10$ |
| --- | ---: | ---: | ---: |
| 100 | 0.382 | 0.1209 | 0.0003642 |
| 300 | 0.256 | 0.0799 | 0.0002395 |
| 1,000 | 0.100 | 0.0311 | 0.0000933 |

A separate galaxy-growth comparison uses one common early normalization chosen to give $\sigma_{8,\Lambda}(0)=0.8111$, the Planck reference value. The 8 $h^{-1}$ Mpc spherical top-hat is distinct from the Gaussian smoothing above. We projected the density–velocity cross response, checked the derivative of $\sigma_8$, and tested the extracted velocity response over seven subhorizon nodes. At $z=0.067$, Lambda gives 0.43285 and the narrow transient 0.43273 for $f\sigma_8$. Beutler et al. measured $0.423\pm0.055$ from 81,971 galaxies. The templates differ by 0.00227 reported standard errors. For exact templates an absolute standard error below $4.16\times10^{-5}$ would give three-sigma separation. The narrow-model velocity estimates vary by less than $10^{-9}$ across the sampled band. About 10.8% of the reference top-hat weight is outside the sampled modes, where response ratios were continued at their endpoints. This is a comparison to a published effective-redshift statistic. It does not reanalyze the galaxy survey window or jointly fit its normalization. [6dF growth measurement](https://academic.oup.com/mnras/article/423/4/3430/1747727) · [Reproduction](python/clock_spatial.py)

## What a simulated region sees, and what a telescope receives

We initialized nonlinear curved Friedmann patches with the full covariance of dust density, local expansion, scalar position and scalar proper-time velocity from the finite-wave-number solution. At the common initial dust age the Friedmann constraint fixes the spatial curvature of every patch. We integrated its scalar and dust to the same elapsed proper time, using a logarithmic scalar coordinate regular through the sharp transition. At $d=0.0003$ and $R=100\,h^{-1}$ Mpc, 17.529% and 17.480% of two separately scrambled sets of 4,096 Gaussian initial states still accelerate at the final age. Starting at $z=5d$ instead of $10d$ gives 17.725% and 17.529%. At $300\,h^{-1}$ Mpc the corresponding $10d$ fractions are 7.886% and 7.837%. At $d=0.001$, $R=100\,h^{-1}$ Mpc, they drop below 0.2%. The finite-gradient linear transfer and the linearized local patch map differ by 0.073% rms relative to the finite-gradient result for the narrow, 100 $h^{-1}$ Mpc case. At all tested widths and radii the discrepancy is below 0.77%. Simulated fractions are conditional on initial statistics, smoothing, local homogeneous evolution and the absence of nonlinear gradients or unresolved small-mode backreaction. They are neither counts of observed regions nor a solution of the full nonlinear inhomogeneous Einstein equations. [Patch protocol](TRANSIENT-PATCH-PROTOCOL.md) · [Correlated ensembles and constraints](results/transient-patches.json)

In the narrow model light has traversed only 0.11192 Mpc comoving since the most recent homogeneous sign change. Equal-time patch fractions cannot be counted by observing distant fields on our past light cone. For a direct propagation calculation we projected the potential change over $0< z< 0.003$ onto microwave multipoles $\ell=2,\ldots,5$ at the same 100 $h^{-1}$ Mpc smoothing. For the same primordial realization we differenced the two ISW transfer functions, integrating $2\dot\Phi\,j_\ell(k\chi)\,dt$ with the model-specific comoving distance and a 2.7255 K reference monopole. Integrating by parts using the constraint potential independently reproduced the weighted transfer differences. The radial-resolution doubling changed the spectrum by less than $1.3\times10^{-7}$ fractionally. The difference-map quadrupole bandpower is $8.712\times10^{-15}\,\mu{\rm K}^2$. The Planck PR3 quadrupole is $225.895^{+533.062}_{-132.369}\,\mu{\rm K}^2$. Even a fully correlated cross term at that measured total amplitude gives an envelope of $2.81\times10^{-6}\,\mu{\rm K}^2$ for this component. Earlier times, unsmoothed modes, primary anisotropy, lensing and local kinematic terms are outside the projection. This comparison supplies no total-sky likelihood. [Cone protocol](TRANSIENT-CONE-PROTOCOL.md) · [Projection](results/transient-cone.json) · [Official Planck release](https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/cosmoparams/)

## Reproduction and what would change the claim

Under the pinned Lean/mathlib environment run the formal file, then the Python programs in this order. They require NumPy, SciPy and CAMB for the spectrum generator. The archived spectrum and compressed original Planck table suffice to run the response tests without downloading data. The spectrum was generated with CAMB 2.0.5. The acquisition URL and SHA-256 of the uncompressed release table are in the cone result. Every projected statistic is conditional on the background, the spectrum and its time or scale window.

~~~sh
cd research/imagined-cosmos/verification/lean
lake env lean TransientResponse.lean
cd ..
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 python/transient_response.py > results/transient-response.json
python3 python/camb_input.py
python3 python/transient_layer.py
python3 python/clock_spatial.py
python3 python/clock_limit.py
python3 python/clock_patches.py
python3 python/cone_response.py
~~~

The mathematical result changes the interpretation of our distance counterexample. A sharp transition remains easy to hide in integrated distances, but its simultaneous sign can vary appreciably across free-falling regions with independently specified ordinary matter fluctuations. To identify an observable signature one must propagate a physically derived transition through our past light cone and separate it from local structure and calibration. To call it a solution of dark energy one must further derive its scale independently. The dimensionless equations still admit a common scaling of the physical density, pressure and squared Hubble rate. Our density, width and $H_0$ remain inputs.
