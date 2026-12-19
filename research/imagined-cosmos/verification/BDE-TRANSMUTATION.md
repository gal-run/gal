# Bound Dark Energy and the transmutation scale

## Candidate screen

Bound Dark Energy (BDE) gives a concrete background calculation from an assumed shared visible and hidden unification boundary and a specified thermal history. It distinguishes the gauge crossover at tens of eV from the late scalar density at meV scales. This extends the earlier comparison of a gauge scale directly with the observed fourth root of the dark-energy density. [Almaraz and de la Macorra, 2019](https://arxiv.org/abs/1812.01133) · [de la Macorra and Lozano Torres, theory and supplementary information](https://arxiv.org/html/2503.19098v1).

The electroweak axion starts with a measured visible coupling. The instanton potential additionally requires explicit baryon-plus-lepton violation, a UV prescription and a supersymmetric spectrum. In the updated estimate the fourth root of the axion amplitude scales as `c^(1/4) epsilon^(5/2) m_gravitino^(3/4)`. The gravitino mass and the Wilson-coefficient normalization are unspecified independently. A tenfold change of the gravitino mass alone changes the fourth root by a factor of 5.62. Rolling also requires a decay constant and initial angle. These inputs leave the late energy density underdetermined. [Nomura, Watari and Yanagida](https://arxiv.org/abs/hep-ph/0004182) · [Updated estimate, Eq. (3)](https://arxiv.org/html/2208.06843).

## Conditional homogeneous solution

The one-loop coefficient is `b0 = 3 Nc - Nf = 3`. With reference MSSM inputs `M_GUT = 1.05e16 GeV` and `alpha_GUT^(-1) = 25.83`, `Lambda_c = M_GUT exp[-2 pi alpha_GUT^(-1)/b0]` gives **33.62238 eV**. The published theory interval is 23–50 eV. Holding the unification scale and theory fixed, the logarithmic slope with respect to the inverse coupling is `-2 pi/3`. The calculation assumes equality of the hidden and visible couplings and a shared thermal initial condition. The visible-coupling extrapolation assumes the MSSM spectrum.

Use the canonical scalar `V(phi) = Lambda_c^(4+2/3) phi^(-2/3)` in spatially flat FLRW. At `a_c = 1.0939e-4 eV / Lambda_c`, set `phi = Lambda_c`, `rho_phi = 3 Lambda_c^4` and `w_phi = 1/3` on the positive-velocity branch. This gives `dot(phi) = 2 Lambda_c^2`. The transition normalization follows the newer paper. The older abstract gives `1.0934e-4 eV`. [Almaraz's thesis, Eqs. (3.36)–(3.42)](https://tesiunamdocumentos.dgb.unam.mx/ptd2018/mayo/0774516/0774516.pdf).

Solve the Friedmann and scalar equations with matter `omega_m = 0.14237` from rounded flat-LambdaCDM Planck physical baryon and cold-dark-matter densities and `omega_r = 4.18e-5` for photons and approximately massless standard neutrinos. These are fixed benchmark physical densities. The Planck values are conditional on its cosmological model. `H100 = 100 km/s/Mpc` defines units. The calculation solves for `H0`, `Omega_phi0` and the scalar density. Inputs are the theory-only values of `Lambda_c` and the benchmark densities. [Planck 2018 cosmological parameters, Table 2](https://arxiv.org/abs/1807.06209).

The initial field is of order `10^-26 M_Pl`. Evolve `ln(a)` and `ln(dot(phi)/Lambda_c^2)` against `ln(phi/Lambda_c)` until `phi/M_Pl = 1e-4`. Then use `ln(a)` as the independent variable through `a = 1`. Repeat with Radau, a tighter tolerance and the switch at `5e-4 M_Pl`. The cases below agree to within `4.2e-10` relative across the reported outputs.

| Theory scale (eV) | Scalar density to the 1/4 power (meV) | w0 | Omega_phi0 | H0 (km/s/Mpc) | Deceleration q0 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 23 | 1.089 | -0.9893 | 0.109 | 39.97 | +0.3387 |
| 33.62238 | 1.676 | -0.9590 | 0.406 | 48.98 | -0.0844 |
| 50 | 2.585 | -0.9213 | 0.795 | 83.31 | -0.5983 |

The central fourth root is about 25% below the project's 2.24 meV reference, equivalent to about 31% of its energy density. The theory endpoints bracket the reference and span both acceleration and deceleration today. They are evaluations at the published endpoints with no probability interpretation. The local sensitivity `d ln(rho_phi0) / d ln(Lambda_c)` is 4.46. Varying the fixed matter input from 0.13 to 0.16 gives 1.674–1.679 meV for the central scale. For the stated thermal history, the pre-transition radiation ratio is about 0.127, or about 0.945 in additional effective neutrino units after electron–positron annihilation. A primordial-abundance test would require a separate BBN calculation.

## Microscopic and vacuum-energy verdict

In undeformed massless four-dimensional supersymmetric QCD, `Nc = 3, Nf = 6` obeys `3 Nc/2 < Nf < 3 Nc`. At the symmetric origin it flows to an interacting infrared conformal theory. The pole of the one-loop running estimates the crossover out of weak coupling. Establishing a confining thermal transition to a single scalar requires more than this pole. The original ADS runaway applies at `Nf < Nc`. Its formal continuation to more flavors on massive branches or away from the physical massless moduli does not supply the proposed single-field potential in this cosmological history. A passage into a different regime would require a specified deformation or trajectory and a derivation of the relevant effective action. [Seiberg, sections 2–4](https://arxiv.org/abs/hep-th/9411149) · [Intriligator and Seiberg, sections 4–5](https://arxiv.org/abs/hep-th/9509066).

A simple supersymmetric mass deformation illustrates the problem. Integrating out five electric flavors with holomorphic masses `m_i` gives `Lambda_1^8 = Lambda_6^3 product(m_i)` in a common matching convention. Each mass enters the new scale with logarithmic slope 1/8. On the weakly coupled D-flat one-flavor branch, setting `Q, Q_tilde` proportional to a canonical field gives `W_ADS proportional to Lambda_1^4 / phi` and `V proportional to Lambda_1^8 / phi^4`. This route changes both the amplitude inputs and the inverse-power slope. A different completion remains possible and needs its own calculation.

A field-independent shift of the effective potential leaves its derivative unchanged and contributes directly to the Friedmann source. The effective scalar calculation uses zero additive vacuum term. The microscopic proposal supplies no demonstrated protection of the total gravitating vacuum energy against threshold contributions. The background benchmark survives as a conditional scalar model. The published minimal SQCD argument does not pass the independent microscopic normalization test.

## Replay

From this directory run `python3 python/bde_background.py` with SciPy available. The [measured output](results/bde-background.json) records the exact replay versions, parameters and numerical checks. The calculation operates without the Euclid/DESI datasets or likelihoods.
