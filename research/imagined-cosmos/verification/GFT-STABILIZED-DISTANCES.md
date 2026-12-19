# Testing a finite accelerating phase with supernova distances

## A one-parameter shape beyond constant density

A positive octic term in the stabilized homogeneous model gives an effective late-time dark density proportional to $C-Da^3$ with $C,D>0$. Here the scale factor is normalized to one today, so $D$ includes the conversion from bounce to present volume. Its present fractional correction is $f=D/C$. In conventional equation-of-state notation,
$$
 1+w(a)=\frac{fa^3}{1-fa^3},
 \qquad
 w_a^{\rm local}=-\left.\frac{dw}{da}\right|_{a=1}
 =-3(1+w_0)(2+w_0).
$$
The density is positive and $w>-1$ throughout the observed past when $0< f< 1$. This relation fixes the slope at the present epoch from $w_0$. The CPL curve $w(a)=w_0+w_a(1-a)$ shares the value and the first derivative at the matching point but can cross $-1$ when extrapolated. The exact octic density retains the prescribed sign in the observed past. [Bounce and stabilization study](GFT-BOUNCE-NORMALIZATION.md)

We use the released 13-coordinate DESI DR2 BAO vector and covariance, with the supernova absolute magnitude marginalized. Pantheon+, the original DES-SN5YR, its DES-Dovekie recalibration, and Union3 enter as four separate likelihood comparisons. They share supernovae or calibration information and also share the BAO observations in our fits. In particular the two DES reductions must not be counted as two independent confirmations. [Pantheon+, *The Astrophysical Journal* 938, 110 (2022)](https://doi.org/10.3847/1538-4357/ac8e04) · [DES-SN5YR, *The Astrophysical Journal Letters* 973, L14 (2024)](https://doi.org/10.3847/2041-8213/ad6f9f) · [DES-Dovekie, *Monthly Notices of the Royal Astronomical Society* 548, stag632 (2026)](https://academic.oup.com/mnras/article/548/4/stag632/8653925) · [Union3, *The Astrophysical Journal* 986, 231 (2025)](https://doi.org/10.3847/1538-4357/adc0a5)

## Separate comparisons under fixed physical calibration

First fix $\omega_m=0.1430$, $r_d=147.09\,{\rm Mpc}$ and the radiation density used in the BAO-only comparison. The octic profile fits two nonnegative coefficients, the present density and its change in the distant past. The opposite-sign control has the same positive present and asymptotic densities but reverses the sign of the change. To check the interpolation in the compressed supernova likelihoods, we also repeat every observed fit with the original full covariance releases at the pinned checksums. The largest absolute difference in the octic likelihood gain is $1.5\times10^{-5}$.

The constant-density comparison uses importance sampling with 4096 Gaussian realizations per sample. The procedure tilts the Gaussian mean along the extra octic derivative after subtracting its projection along the constant-density derivative. We refit both models for each realization and restore the null measure with the exact Gaussian likelihood ratio. The resulting tail estimates condition on the fixed physical calibration, the survey covariances and the fitted null. They do not combine the surveys or marginalize over independent CMB parameters.

| Supernova likelihood | Octic $\Delta\chi^2$ | Best $f$ | Conditional null tail |
|---|---:|---:|---:|
| Pantheon+ | 3.36 | 0.079 | $0.0344\pm0.0008$ |
| DES-SN5YR | 11.38 | 0.137 | $0.000378\pm0.000011$ |
| DES-Dovekie | 5.15 | 0.092 | $0.0121\pm0.0003$ |
| Union3 | 6.04 | 0.155 | $0.00696\pm0.00018$ |

All four conditional fits prefer the positive correction. Their opposite-sign controls return the constant-density boundary to numerical precision. The fit to the original DES sample crosses a one-sided Gaussian-equivalent $3\sigma$ threshold under this conditional comparison. Its recalibration produces a smaller gain, and the conditional result varies substantially across the catalogs. [Fixed-calibration and covariance replays](results/gft-stabilized-supernova.json)

## Acoustic-scale and CPL comparisons

Next include the released DESI compressed CMB likelihood on $(\theta_*,\omega_b,\omega_{bc})$ with its covariance and fit those parameters through the model. We integrate the background, the sound horizon and the distance to last scattering with standard photons and neutrinos, using the calibrated recombination and drag redshift approximations of the existing early-sector replay. The $\Lambda$CDM limit reproduces that solver. Increasing the quadrature order and shifting the recombination redshift by $\pm0.1$ check sensitivity to those numerical ingredients. This is a compressed acoustic-scale analysis. It uses neither a full CMB perturbation likelihood nor an independent fit to the growth of structure. [DESI DR2 cosmological constraints, *Physical Review D* (2025), Eqs. (35)–(36)](https://doi.org/10.1103/tr6y-kpc6)

| Data paired with compressed CMB and BAO | Octic $\Delta\chi^2$ | CPL $\Delta\chi^2$ | Octic $w_0$ | Octic local $w_a$ |
|---|---:|---:|---:|---:|
| No supernovae | 0.01 | 7.95 | $-0.985$ | $-0.047$ |
| Pantheon+ | 3.00 | 7.53 | $-0.917$ | $-0.269$ |
| DES-SN5YR | 10.67 | 17.92 | $-0.843$ | $-0.544$ |
| DES-Dovekie | 4.79 | 10.73 | $-0.900$ | $-0.331$ |
| Union3 | 5.09 | 13.73 | $-0.831$ | $-0.595$ |

Each gain is compared with the constant-density fit for that same row. CPL has a second free equation-of-state parameter and gives lower minimum $\chi^2$ in each fit. The octic slope relation leaves a nontrivial signature to test, but here the sign preference is driven by the supernova comparisons and is weaker for the recalibrated DES sample. These are background fits to existing data and do not constitute independent validation of the projected quantum-gravity interaction. [Acoustic likelihood replay](results/gft-stabilized-cmb.json)

The same positive density history also admits a canonical scalar realization in GR on any observed interval where $\rho>0$. Energy conservation gives $\dot\phi^2=\rho+p=D_\rho a^3$ and a potential $U=C_\rho-\tfrac32D_\rho a^3$, where $C_\rho,D_\rho$ are the corresponding energy-density coefficients. Integrating $\dot\phi/H$ gives $U(\phi)$ on that interval. Its rest-frame sound speed is one. Thus distances alone cannot identify a quantum-gravity origin for the curve. A mechanism-specific perturbation prediction and an independently calibrated scale are separate tests.
