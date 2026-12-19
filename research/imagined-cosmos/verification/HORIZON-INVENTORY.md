# An independent matter inventory and a vacuum-shift theorem for a future horizon

The exact Planck–horizon midpoint prescription fixes the holographic coefficient to $C=\sqrt{8\pi/3}$. For flat expanding Einstein universes extending to infinite future proper time, the actual null horizon cannot coexist with a strictly positive uniform lower bound on the remaining density when $C\ge1$. Independently, low-redshift measurements of ordinary and total matter put the fixed law on the wrong side of a predeclared Pantheon test. Neither result presumes the microscopic origin of the measured acceleration. The Octic hypothesis is a different candidate.

## Independent matter prediction

The frozen observable is the high-redshift mean minus the low-redshift mean of standardized supernova magnitudes relative to coasting. The redshift intervals are 0.20–0.60 and 0.025–0.08. The common intercept cancels. We used the full forty-bin Pantheon statistical and systematic covariance. The independent anchors are six angular megamaser distances with 250 km/s peculiar-velocity uncertainty, the primordial deuterium abundance with the LUNA nuclear rate, and six relaxed X-ray clusters at $z< 0.16$. The cluster likelihood includes mass covariance, cosmology-dependent X-ray geometry and the authors' lensing calibration. The simulation-derived depletion prior is the corrected published interval [0.71,0.87]. The original public configuration retains an older depletion normalization. [Pantheon](https://doi.org/10.3847/1538-4357/aab9bb) · [Maser distances](https://doi.org/10.3847/2041-8213/ab75f0) · [LUNA Table 1](https://www.nature.com/articles/s41586-020-2878-4/tables/1) · [Cluster analysis](https://doi.org/10.1093/mnras/stab3390) · [Author release](https://github.com/abmantz/fgas-cosmo/tree/759723f51e236f1932648fbe32bd86b207694196)

| Quantity | Exact future horizon | Flat constant vacuum |
|---|---:|---:|
| Supernova-only best $\Omega_m$ | 0.01661 | 0.29625 |
| Raw anchors, median $\Omega_m$ (central 95%) | 0.2807 [0.2088, 0.3638] | 0.2730 [0.2026, 0.3544] |
| Predicted contrast, posterior mean (mag) | 0.00849 | 0.12930 |
| Observed contrast (mag), both columns | $0.15702\pm0.02191$ | $0.15702\pm0.02191$ |
| Raw-calibration one-sided predictive tail | $4.03\times10^{-10}$ | 0.1667 |
| Gaussian-equivalent tail | 6.14 | 0.97 |
| Author-compressed calibration tail | $2.15\times10^{-10}$ | 0.1614 |
| Full joint profile deviance, common additive normalization | 106.39 | 65.54 |

The sign and $p< 0.00135$ decision rule were specified before this calibration was applied. These are model-conditional predictive tails using previously analyzed supernovae. The authors' compressed and raw results share the same cluster observations. Two fixed-seed scrambled quasi-Monte Carlo integrations of 262,144 samples each agree on the horizon tail to 0.0004 Gaussian-equivalent standard deviations. The effective raw-calibration sample counts exceed 37,000. The independent compressed calculation uses Gauss–Hermite quadrature and ordinary Monte Carlo. The authors' compiled cluster likelihood agrees across 32 cosmological and nuisance settings to $1.4\times10^{-12}$ in deviance.

Fitting the baryon density and expansion alone forces the original horizon best point past the physical floor but barely changes the supernova fit. At the independently calibrated abundance, $H_0\ge115.9$ km/s/Mpc would be needed to fit the observed baryons inside $\Omega_m=0.01661$. The observed six-galaxy determination gave $73.9\pm3.0$ km/s/Mpc. With the published gas calibration the complete profile comparison differs by 40.84 in deviance. We supply no Gaussian conversion for the comparison between these nonnested model families. With the coefficient free the profile is near $C=0.833$. Extending the depletion interval downward allows a fit near 0.120 with no nonbaryonic matter. The original individual maser distance posterior chains are approximated through the distances and asymmetric confidence intervals in the paper. The raw optimization uses a numerical lower scatter bound of 0.001. The uncertainty integration includes zero intrinsic scatter.

## Mathematical scope

Let $H^2\ge v+F(1/D^2)$ with $v>0$, $F$ nonnegative and nondecreasing, and $D(t)=\int_0^\infty a(t)/a(t+s)\,ds$. The speed of light is one. Let $b$ be the infimum of expansion over all future proper time. The comparison $a(t+s)\ge a(t)e^{bs}$ gives $D(t)\le1/b$. Applying Friedmann again shows that some $x=b^2>0$ must satisfy

$$ x-F(x)\ge v. $$

For $F(x)=C^2x$ this rules out $C\ge1$. With $0< C< 1$, the de Sitter boundary gives the sharp solution $H^2=v/(1-C^2)$. An observer's isotropic tidal acceleration per unit separation shifts by $\delta v/(1-C^2)$. More generally $(1-F'(x))dx/dv=1$ on a differentiable de Sitter branch. The Lean derivation starts at the derivative of the scale factor and bounds the infinite light-travel integral itself. A positive vacuum floor can be a genuinely independent field contribution. The proof would need different premises for signed cancellation, a finite future, curvature contributions of unfavorable sign, or a modified Friedmann equation.

Equation 2.27 of Hu et al. describes local branches, including a positive-vacuum branch with vanishing horizon fraction. The derivative of $D/a$ loses an integration constant. Its limit at infinity distinguishes the actual null integral. For one published-class branch evaluated here the local initial value is 1 and independent null quadrature gives 0.54876 in the same units. The local evolution passes its differential relation. Seven illustrative residuals exceed $10^{-4}$. The eighth is a resolved $1.68\times10^{-8}$, with quadrature and differential estimates agreeing within $1.5\times10^{-13}$. In each case a separate positive analytic lower bound follows by integrating the dust-free radius equation. No claim of priority or external replication is made. [Li](https://doi.org/10.1016/j.physletb.2004.10.014) · [Hu et al.](https://doi.org/10.1088/1475-7516/2015/08/012) · [Kim, Lee and Lee](https://doi.org/10.1209/0295-5075/102/29001)

## An early-universe observable and its limitations

Applying the horizon law to a separate inflaton vacuum that ends at reheating leaves a tensor-spectrum feature at $kD_{\rm post}=2.37286$. This is conditional on a constant inflationary vacuum, a standard graviton mode equation and an adiabatic initial state. For $0\le\epsilon\le\epsilon_{\max}< 1$ from exit to reheating and other sectors obeying the null energy condition, the horizon relation requires $\epsilon\ge \Omega_D(1-\sqrt{\Omega_D}/C)$. Writing $X$ for the maximum $\Omega_D$ allowed by this inequality gives $kD_{\rm post}\ge C/\sqrt X-1/(1-\epsilon_{\max})$. For example $\epsilon_{\max}=0.01$ requires $kD_{\rm post}\ge27.42$. This is a necessary bound on a sustained epoch, with no local slow-roll assumption outside it.

The early power-law limit gives $n_T=-2(C-1)$. Assuming $\Delta_{T2}\propto k^2$, the infrared integral is finite precisely when $C< 3$. The original constant lies just below the boundary. A transparent tensor integration and two CLASS photon-hierarchy calculations recover exponent two. CAMB's native tensor transfer gave 1.799 at its available very-low-$k$ grid and failed the specified independent slope comparison. We retain that disagreement. The late distance projection is indicative, the high-curvature quantum regime is unknown, and the calculation does not establish a measured tensor quadrupole or an absolute vacuum scale. [Abbott and Wise](https://doi.org/10.1016/0550-3213%2884%2990329-8) · [Zaldarriaga and Seljak](https://doi.org/10.1103/PhysRevD.55.1830) · [Planck](https://doi.org/10.1051/0004-6361/201833887)

## Reproduction

Run from the verification directory in the recorded Python environment with a C++ compiler available. The original release including its license is in the inputs directory. The source-check program requests the pinned author files and reconstructs the numerical rows.

~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python python/inventory_inputs.py
python python/inventory_sources.py
python python/horizon_inventory.py > results/inventory-fit.json
python python/inventory_prediction.py > results/inventory-prediction.json
python python/inventory_crosscheck.py > results/inventory-crosscheck.json
python python/horizon_vacuum_shift.py > results/inventory-vacuum-shift.json
python python/horizon_primordial.py > results/inventory-primordial.json
python python/horizon_tensor_sky.py > results/inventory-tensor-sky.json
python python/inventory_replay.py
(cd lean && lake env lean HorizonInventory.lean)
~~~

The input manifest records immutable paper and repository hashes. The numerical deuterium row is re-extracted when publisher HTML changes. The clean replay compares complete independent executions byte for byte. The Euclid and DESI holdouts were reserved throughout. The observational result changes the paper's treatment of the fixed horizon rule. A viable replacement still owes a mechanism that absorbs independent vacuum shifts, yields a small positive scale from other measured physics and survives an independent observing team's test.

At fixed measured gravity and four-form fluxes, exact vacuum-shift invariance constrains the action. A full-sky supernova contrast tests one compact geometry and its expanding continuation. [Fixed-flux field equations and directional evidence](FOUR-FORM-CLOCK.md)
