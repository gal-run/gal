# Protocol of the observer-boundary test (texts as posted)
Registration and three amendments, each posted on pull request 5394 before the run it concerns. The texts below are the posted ones.

---

Registration: private record monorepo#5394 comment 7424154503

## Registration: does Stenflo's boundary condition give Ω_Λ ≈ 0.67 and remove the H₀ tension?

Unit `COSMOS-OBSERVER-BOUNDARY-20261204`, started by the agent under the founder's standing directions "New-idea screening" and "Attack the cancellation". Posted before any code of this unit exists. It does not predict the observed acceleration scale: it tests one published prediction of the dark-energy fraction and the two consequences its author draws from it.

### The claim

Stenflo proposes in five papers that the constant term in the redshift-distance relation is not a property of the dynamics. The scale factor as a function of proper time, a(t), obeys the flat Friedmann equation with matter and radiation only. The scale factor along the past light cone, a(r), obeys the same equation with an added constant, so distances are those of flat ΛCDM.

* arXiv:1901.01317 and arXiv:1909.01731 (Astrophys. Space Sci. 364, 143): a periodic condition in Euclidean conformal time gives Λ = 2π²/r_u², with r_u the particle horizon, hence Ω_Λ = (2/3)(π/x_u)², x_u = ∫₀^∞ dz/E(z). Published: 67.2%, 66.3% without radiation, 93.1% for radiation only. In these two papers Λ acts at every epoch and the baryon density has to rise to the total matter density.
* arXiv:2010.07743 (J. Phys. Commun. 4, 105001): the same formula; the dynamics are now those of the "intrinsic" Friedmann model with H_F0 = H₀√(1 − Ω_Λ) (its eq. 19), "the age of the universe according to the intrinsic Friedmann model is 9.7 Gyr".
* arXiv:2302.13820 (Universe 2023): a perturbation h(r) of the spatial metric (its eq. 6) obeys ∇²h + 2Λh = 0 (eq. 14); ψ = rh vanishes at r = 0 and at r_c, and "only the single-wavelength mode satisfies the observational constraints", so Λ = 2π²/r_c², x_c ≈ 3.13, Ω_Λ ≈ 0.671. Age 15.52 Gyr for H₀ = 73.2. The acoustic angle is θ_* = r_*/D_* with D_* computed without Λ (eqs. 38, 41), so that H₀ = c x_* θ_*/r_* (eq. 42) and H₀,SN/H₀,CMB = x_*/x_st.cosm ≈ 1.099 (eq. 47), against the observed 1.086 ± 0.021.
* arXiv:2506.12279 (2025): a different derivation. H² = H_x² + H_y² + H_z² with each term equal to (ȧ/a)² at the observer (eqs. 10 to 12), so H₀² = 3(ȧ/a)₀² and the constant is Ω_X = 2/3 exactly (eq. 17), Ω_M + Ω_R = 1/3. Ratio 1.093 (eq. 36), age 2/(√3 H₀) = 15.4 Gyr (eq. 39).

### What will be computed

Flat background, T_CMB = 2.7255 K, N_eff = 3.046, so Ω_r h² = 4.184 × 10⁻⁵. Planck 2018 (TT,TE,EE+lowE+lensing) published values, used as numbers only: 100θ_* = 1.04109 ± 0.00030 (the TT,TE,EE+lowE value), ω_b = 0.02237, ω_m = 0.1430 ± 0.0011, z_* = 1089.92, r_* = 144.43 Mpc, H₀ = 67.36, Ω_Λ = 0.6847. Distance ladder as the papers quote it: 73.2 ± 1.3.

**P, reproduction.** Solve Ω_Λ = (2/3)(π/x_c)² (a) with radiation at h = 0.674 and at h = 0.732, (b) without radiation, (c) for radiation only. Compute the age of the 2023 paper (its eq. 35 with radiation kept) and of the 2025 paper at H₀ = 73.2, and the ratios x_*/x_st.cosm at Ω_Λ = 0.671 and at 2/3 with z_* = 1089.92. P holds if, at one of the two values of h, Ω_Λ is within 0.002 of 0.672 or 0.671, the two other fractions are within 0.002 of 0.663 and 0.931, the ages are within 0.05 Gyr of 15.52 and 15.4, and the ratios are within 0.003 of 1.099 and 1.093. Every number is reported at both values of h.

**Item 1, the mode number.** The 2023 condition admits ψ = sin(nπr/r_c) for every integer n, which gives Ω_Λ = n²π²/(6x_c²). Solve for n = 1, 2, 3, 4 and report the values. Reported, not judged.

**Item 2, the Hubble constant with the theory's own matter density.** The papers take r_* = 144.4 Mpc from Planck. That number belongs to ω_m = 0.1430. In the theory Ω_M is fixed (1 − Ω_r − 0.671, or 1/3 − Ω_r), so ω_m = Ω_M h² is not free once h is. The papers state that the physics before recombination is unchanged.
* h_A: the h for which r_*(Ω_M h², ω_b)/D_*(h) = θ_*, with D_* without Λ as in the papers, and r_* = ∫ c_s dη from a = 0 to a_* with c_s = c/√(3(1 + R)), R = 3ρ_b/4ρ_γ, the expansion rate that of matter and radiation. z_* is taken from the fitting formula of Hu and Sugiyama (1996) at the same densities, and separately held at 1089.92; both are reported and the fitting-formula value is judged. The integral is first checked at Planck's own densities, where it must return 144.43 Mpc within 0.3%; the ratio found there multiplies every r_* of the item.
* h_B: √(0.1430/Ω_M), the h at which the theory has the matter density that the acoustic peaks measure.
* h_P: c x_* θ_*/(100 × 144.43), the papers' own evaluation.

**Item 3, exact statements** (Lean for (a), (b), (c); SymPy for all).
(a) For a function of distance alone, f(|x|), the squared gradient is f′(r)²: the three Cartesian terms add up to one f′², not to three. So for z = a(η₀)/a(η₀ − r) − 1 in a Friedmann metric the redshift gradient at the observer is (ȧ/a)₀ in every direction, and the 2025 paper's eq. 12 is tested against this.
(b) If H₀² = 3(ȧ/a)₀² and the term along the line of sight is (8πG/3)(ρ_M + ρ_R), the constant is 2/3 of H₀²; with d − 1 transverse directions it would be (d − 1)/d.
(c) For a = (t/t₀)^(2/3), t₀ ȧ/a = 2/3. With H_F0 = H₀√(1 − Ω_Λ) the age is 2/(3H₀√(1 − Ω_Λ)), which exceeds 2/(3H₀) for Ω_Λ > 0; the 2020 paper's 9.7 Gyr is compared with both at H₀ = 67.4 and Ω_Λ = 0.685.
(d) For the metric of the 2023 paper's eq. 6, to first order in h: the Ricci components R_rr, R_θθ and R_tt from the metric. The paper's eq. 9 has −(1/2)r²∇²h in R_θθ. I test whether a term −(1/2)r h′ is missing, whether the rr and θθ equations with an isotropic source force h″ = h′/r (h = A + Br², constant spatial curvature), and whether sin(kr)/r satisfies that for any k ≠ 0.
(e) In the metric of eq. 6 with h = 0, light obeys dr = dt/a(t), so the distance to redshift z is ∫ dz/(ȧ/a) with the a(t) of the same metric.

**Item 4, the record of the published values** (description, outside the verdict): fraction, age, treatment of the early universe and derivation in each of the five papers, in one table.

### Verdict rule

1. P fails → "not reproduced", and the items are reported as descriptions.
2. Otherwise, with the 2025 value Ω_M = 1/3 − Ω_r: if h_A and h_B differ by more than 5% of h_B → **"the Hubble-constant agreement does not survive the theory's own matter density"**. If they differ by at most 2% and both lie within 2.6 of 73.2 → "the Hubble-constant agreement holds with the theory's own matter density". Anything else → "undecided".
3. Item 3 is reported whatever the verdict. The verdict says nothing about the derivations; item 3 does.

The same numbers with the 2023 value Ω_Λ = 0.671 are reported beside it.

### Hand estimates, disclosed

Rough, by hand, without radiation unless said: n = 1 gives Ω_Λ ≈ 0.31, n = 3 about 0.86. h_B ≈ 0.655 (2025) and 0.659 (2023). With r_* ∝ ω_m^(−1/4), h_A ≈ 0.81 and ω_m ≈ 0.22 there. h_P ≈ 0.733. Age of item 3(c) at 67.4 and 0.685: 2/(3H₀) = 9.67 Gyr and 2/(3H₀√0.315) = 17.2 Gyr. I expect P to hold, (a) to contradict eq. 12, (d) to find the missing term and h = A + Br², and the first verdict of rule 2.

### Method

SciPy quadrature and root finding for the main run (relative tolerance 10⁻¹²). Independent check in mpmath at 30 digits with its own integrands, sharing no code: every reported fraction, age, ratio and h to 10⁻⁷. SymPy rederives the identities of item 3 from the metric without reading the Lean module. Lean 4 with Mathlib for 3(a) to 3(c), with the usual fresh build, kernel replay and missing-theorem control.

### Prior work

INSPIRE on 2026-12-04: the five papers are cited by 1 to 3 papers each, all by the author except Gaztañaga (arXiv:2101.07368), Escamilla-Rivera and Gamboa (arXiv:2202.06907) and Paliathanasis (arXiv:2405.20683). I found no test of the Hubble-constant claim and no recomputation of the fractions. I read the 2020, 2023 and 2025 papers in full, and the abstract, the derivation of the formula, the numerical results and the conclusions of the 2018 and 2019 papers. One may exist where I did not look.

### Not tested

Supernova distances (in the theory they are those of flat ΛCDM with Ω_m = 1/3), the growth of structure, differential ages of galaxies, the full microwave-background spectrum. No Euclid or DESI data. The project has not solved dark energy.

---

Amendment 1: private record monorepo#5394 comment 7424266258

## Amendment 1 to the registration of `COSMOS-OBSERVER-BOUNDARY-20261204`, posted before the first run of any script

No numerical or SymPy script of the unit has run. The registration stands; this fixes what it left open.

1. **Files that will run** (SHA-256):

```
6626b99c3343978f2ec3aa4c6d3bf7e48988f43998324a2c9a98bc6c9423a645  python/observer_boundary.py
fda926c3e8b4abe978b3a6e2fb14fe869e1086d28a8c647c0ee94d654d258556  python/observer_boundary_checks.py
567e8c0653f560dcb0d8b4acee00533ca82d025d5b70802a0d6b087b268f73a9  python/observer_boundary_identities.py
77a04412535817981f268033f010e9d539da9d69ca478e9baa40b6b96fb5fee0  lean/ObserverBoundary.lean
aa7dfd56b3f1d2486873f4e69d64d09d974c76b9445e688c14c512ca519633ed  scripts/observer_boundary_replay.sh
```

2. **Constants not named in the registration.** Photons alone: Ω_γ h² = 2.4728 × 10⁻⁵ (2.7255 K), used in R = 3ρ_b/4ρ_γ. 1/(km s⁻¹ Mpc⁻¹) = 977.7922 Gyr. Integrals are taken in √a in the main run and in a in the check.
3. **Roots.** The fractions are roots of Ω_Λ − n²π²/(6x_c²) between 10⁻⁶ and 1 − Ω_r − 10⁻⁹; h_A and h_P are roots between 0.4 and 1.4. h_P is the root of D_*(h) θ_* = 144.43 Mpc with z_* = 1089.92, which is the papers' eq. 42 with Ω_r depending on h.
4. **Lean.** Seven theorems: `gradient_norm`, `redshift_gradient` (3a), `constant_two_thirds`, `constant_general` (3b), `intrinsic_age`, `intrinsic_age_exceeds` (3c), and `curvature_profile` (the algebraic step of 3d). The statement about a = (t/t₀)^(2/3) in 3(c) is left to SymPy. The module was compiled four times on the worker while I wrote it: three failures (two imports that are not built there, one lemma name) and one clean compile. The registered replay follows.
5. **SymPy** tests 3(d) as registered and reports the first-order R_rr, R_θθ, R_tt and R_tr from the metric; if a statement I expected fails, the line says so and the result document reports it.

---

Amendment 2: private record monorepo#5394 comment 7424285239

## Amendment 2 to `COSMOS-OBSERVER-BOUNDARY-20261204`, posted before the run it concerns

The first run (2026-12-04 21:07:49 UTC) stopped in the main script before it produced any number: SciPy's `brentq` refuses a relative tolerance of 4 × 10⁻¹⁶ ("rtol too small (4e-16 < 8.88178e-16)"), at the first root. The check script then stopped because there was no result file. The identities script, which does not depend on either, completed: 19 identities hold, including every statement of item 3(d) as I expected it. I have seen that output and no number of P, item 1 or item 2.

Change: `rtol=4e-16` becomes `rtol=1e-15` in the three root-finding calls of `observer_boundary.py`. Nothing else changes. Digests of the files of the second run:

```
55ebc0e0c016d597c89f7fafc03b12fc55fc1fb705a21edbe97777f23a60057f  python/observer_boundary.py
fda926c3e8b4abe978b3a6e2fb14fe869e1086d28a8c647c0ee94d654d258556  python/observer_boundary_checks.py
567e8c0653f560dcb0d8b4acee00533ca82d025d5b70802a0d6b087b268f73a9  python/observer_boundary_identities.py
77a04412535817981f268033f010e9d539da9d69ca478e9baa40b6b96fb5fee0  lean/ObserverBoundary.lean
aa7dfd56b3f1d2486873f4e69d64d09d974c76b9445e688c14c512ca519633ed  scripts/observer_boundary_replay.sh
```

---

Amendment 3: private record monorepo#5394 comment 7424314834

## Amendment 3 to `COSMOS-OBSERVER-BOUNDARY-20261204`, posted before the run it concerns

The second run (2026-12-04 21:08:33 UTC) completed the main script and the identities; the Lean replay passed (seven theorems). The independent check stopped at the first h_A: my helper `miss(h, m=m)` took a second argument, and mpmath's `findroot` passed the two ends of the bracket as two arguments. It is a fault of the check script only.

**What I have seen.** The main result file, in full. The registered verdict is "not reproduced": P fails on one criterion of the six, the 2025 paper's ratio (1.0977 at h = 0.674 and 1.0976 at 0.732, against the published 1.093 and a limit of 0.003). The five others hold: Ω_Λ = 0.6719 and 0.6712, 0.6627 without radiation, 0.9313 for radiation only, ages 15.52 and 15.42 Gyr, and the 2023 ratio 1.0990. The verdict rule is not changed, and the items are reported as descriptions as the rule says: h_A = 0.818, h_B = 0.655, h_P = 0.723 for the 2025 constant.

**Change.** `def miss(h, m=m):` becomes `def miss(h):` in `observer_boundary_checks.py`. The main script and the identities script are unchanged, and the whole run script is run once more so that one log covers the committed files. Digests:

```
55ebc0e0c016d597c89f7fafc03b12fc55fc1fb705a21edbe97777f23a60057f  python/observer_boundary.py
52a2ce047141299f9f24e8defa8223b9e7e7225619bd0c0ead37e77a95bcc72a  python/observer_boundary_checks.py
567e8c0653f560dcb0d8b4acee00533ca82d025d5b70802a0d6b087b268f73a9  python/observer_boundary_identities.py
77a04412535817981f268033f010e9d539da9d69ca478e9baa40b6b96fb5fee0  lean/ObserverBoundary.lean
aa7dfd56b3f1d2486873f4e69d64d09d974c76b9445e688c14c512ca519633ed  scripts/observer_boundary_replay.sh
```
