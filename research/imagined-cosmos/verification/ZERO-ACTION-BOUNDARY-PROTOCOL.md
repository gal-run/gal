# Protocol: does a causal boundary with zero flux give Ω_Λ ≃ 0.70?

The registration and its 4 amendments, as posted on pull request 5390 of gal-run/monorepo, each before the work it concerns. None was edited after posting. Result: [ZERO-ACTION-BOUNDARY.md](ZERO-ACTION-BOUNDARY.md).

| Post | Posted (UTC, 2026-12-01) | Before |
| --- | --- | --- |
| Registration (private record monorepo#5390 comment 7324874938) | 20:32:56 | any code, proof build or run |
| Amendment 1 (private record monorepo#5390 comment 7325708547) | 21:04:42 | the first run of any numerical or symbolic script (2026-12-02 07:01:25 UTC) |
| Amendment 2 (private record monorepo#5390 comment 7325928965) | 21:13:23 | the same first run (2026-12-02 07:01:25 UTC) |
| Amendment 3 (private record monorepo#5390 comment 7326376614) | 21:30:44 | the same first run (2026-12-02 07:01:25 UTC) |
| Amendment 4 (private record monorepo#5390 comment 7327053762) | 21:57:03 | the same first run (2026-12-02 07:01:25 UTC) |

## Registration, posted 20:32:56 UTC

*Registration: does a causal boundary with zero flux give Ω_Λ ≃ 0.70?*

Unit `COSMOS-ZERO-ACTION-BOUNDARY-20261201`, self-paced under the founder's standing directions of 2026-12-01 (new-idea screening; attack the cancellation). Posted before any code, build or run for this unit. Before posting I read the sources below, searched the papers that cite them, and made the hand estimates disclosed at the end.

### The claim

Gaztañaga, MNRAS 494, 2766 (2020), arXiv:2003.11544 ("G20"), and MNRAS 502, 436 (2021), arXiv:2101.07368 ("G21"). A boundary condition on the region M_§ inside a primordial causal boundary of comoving size χ_§ fixes the cosmological constant: Λ = 4πG⟨ρ + 3p⟩ (G20 eq. 17, G21 eq. 20). A constant vacuum energy then cancels, and the observed ρ_Λ = ⟨ρ_m/2 + ρ_r⟩ (G20 eqs. 18 to 20, G21 eq. 23).

* G20 evaluates the average "as the integral to χ_§ in the light-cone" (eq. 22). For Ω_Λ = 0.69 ± 0.01 and Ω_r = 4.2 × 10⁻⁵ it finds χ_§ = 3.149 ± 0.006 c/H₀ and a_§ = 0.933 ± 0.006, with χ_0 = 3.200 and χ_CMB = 3.145 at a_* = 9.2 × 10⁻⁴; "If we set Ω_r = 0 we find a_§ = 0.86 and χ_§ = 3.081".
* The boundary subtends θ_§ = χ_§/χ_CMB ≃ 60° on the microwave background, which G20 identifies with the lack of correlations above 60°. It then reverses the argument: "From Fig. 3 we roughly estimate θ_§ ≃ 60 ± 3 deg. to find (using Eq. 22) Ω_Λ = 0.7 ± 0.1", a prediction "independent of other measurements for Ω_Λ".
* G21 derives the same condition from a vanishing on-shell action, with the on-shell matter Lagrangian −ρ and the statement that the on-shell action is a boundary term (eqs. 8 and 13). It evaluates the average with a further factor (eq. 31): χ_§ = 3.34 ± 0.18 and a_§ ≃ 1.08 ± 0.16 for Ω_Λ ≃ 0.7 ± 0.1 (χ_0 = 3.26), θ_§ ≃ 60°.
* Camacho-Quevedo and Gaztañaga, JCAP 04 (2022) 044, arXiv:2106.14303 ("CG22"), later measured the angle on Planck maps, θ_H = 65.9 ± 9.2° (their eq. 4.2), and compare it with χ_§.

**Question.** Does Ω_Λ ≃ 0.70 follow, with no fitted number, from the boundary condition and the measured angle?

### Definitions

Units c = H₀ = 1, flat space. E(a)² = Ω_m a⁻³ + Ω_r a⁻⁴ + Ω_Λ with Ω_m = 1 − Ω_Λ − Ω_r; η(a) = ∫₀^a da′/(a′²E); χ_0 = η(1); χ_CMB = η(1) − η(a_*) with a_* = 9.2 × 10⁻⁴; θ_§ = χ_§/χ_CMB. For a weight w(a), a_§ is the root of ∫₀^{a_§} w(a) [Ω_m a⁻³ + 2Ω_r a⁻⁴ − 2Ω_Λ] da = 0, and χ_§ = η(a_§). The fraction at entry is Ω_Λ/E(a_§)². Measures:

* (A), published in G20 eq. 22: w = a η²/E, the three-dimensional integral ∫dχ χ² a³ along χ = η(a). G21 appendix B states the step: "we need to update time to the light cone dt = dχ/a".
* (A′), G21 eq. 31 as printed: w = a η² [1 − cos(χ_§/η)]/E. (A″): the same with the factor held at 2 where χ_§/η ≥ π, since a spherical cap cannot exceed the sphere.
* (B), the four-volume inside the cone χ ≤ η(t), which is what G20 eq. 17 names ("the volume inside the lightcone"): w = a² η³/E.
* (C), the four-volume of the comoving ball χ ≤ χ_§ over the same span of time: w = a²/E.

Ω_Λ(θ) under a measure is the Ω_Λ at which θ_§ = θ, with Ω_r = 4.2 × 10⁻⁵. If θ_§(Ω_Λ) is not monotone on 0.02 to 0.98 I report that and use the branch through 0.69.

### Items

1. **Reproduction of G20, measure (A).** At Ω_Λ = 0.68, 0.69, 0.70 with Ω_r = 4.2 × 10⁻⁵, and at 0.69 with Ω_r = 0: a_§, χ_§, χ_0, χ_CMB, θ_§. Precondition P for the verdict: at 0.69 with radiation, |a_§ − 0.933| ≤ 0.01 and |χ_§/χ_CMB − 3.149/3.145| ≤ 0.01. Reported against a tolerance of 0.03 and outside the verdict: χ_§ (3.149), χ_0 (3.200), χ_CMB (3.145). Judged separately, as the paper's statement about Ω_r = 0: |a_§ − 0.86| ≤ 0.01 and |χ_§ − 3.081| ≤ 0.03.
2. **The angle and the fraction, measure (A).** θ_§ at Ω_Λ = 0.1, 0.2, …, 0.9 and its limit as Ω_Λ → 1; Ω_Λ(θ) at 57°, 60°, 63° (G20's reading) and at 65.9° − 18.4°, 65.9° − 9.2°, 65.9°, 65.9° + 9.2°, 65.9° + 18.4° (CG22). I68 and I95 are the intervals of Ω_Λ for the angle within one and two of CG22's standard deviations. Reported outside the verdict: whether the interval for 57° to 63° lies inside 0.6 to 0.8, as G20 states.
3. **The measure.** At Ω_Λ = 0.69: a_§, χ_§, θ_§ and the fraction at entry under (A), (B), (C); Ω_Λ(60°) and Ω_Λ(65.9°) under each. For Ω_r = 0 the fraction at entry is a pure number under each measure; I compute the three numbers.
4. **Exact statements,** proved in Lean and rederived in SymPy:
   (a) for any expansion history, a²a″ = (a²a′)′ − 2aa′². The integral of R⁰₀ over the history of a comoving region is therefore the flux of the expansion through its first and last time slices plus a bulk term of fixed sign; it is not a boundary term. In a matter era, a = t^(2/3), the three terms of ∫a²a″dt are −2/9, +2/3 and −8/9 per unit time.
   (b) Under (C) with matter and Λ from the start of the expansion, the condition is sinh 2T = 4T with T = (3/2)√(Λ/3) t_§. It has one positive root; the fraction at entry is tanh²T and Λt_§² = 4T²/3.
   (c) On solutions, (R − 2Λ)/16πG − ρ = [Λ − 4πG(ρ + 3p)]/8πG, and (R − 2Λ)/16πG + p = [Λ + 4πG(ρ − p)]/8πG. With the on-shell Lagrangian p in place of −ρ, a vanishing on-shell action gives Λ = −4πG⟨ρ − p⟩, negative for pressureless matter. Brown, Class. Quantum Grav. 10, 1579 (1993), after his eq. 2.17: the two on-shell values differ by surface integrals that do not change the equations of motion.
   (d) For any average, a constant vacuum energy drops out of Λ/8πG + ρ_vac under the rule.
   Lean proves uniqueness of the root in (b) if Mathlib's lemmas on sinh allow it within the unit; otherwise it is shown by interval arithmetic and the result says so.
5. **G21's formula, measures (A′) and (A″),** at Ω_Λ = 0.6, 0.7, 0.8 with Ω_r = 4.2 × 10⁻⁵: all roots a_§ between 0.3 and 3, χ_§, χ_0, θ_§. Reproduced if, at 0.7 under (A′), the root nearest 1.08 has |a_§ − 1.08| ≤ 0.02, |χ_§ − 3.34| ≤ 0.03 and |χ_0 − 3.26| ≤ 0.03. Outside the verdict. G21 does not give a_* for its angle; I use 9.2 × 10⁻⁴.

### Verdict rule

* If P fails: **not reproduced**.
* Otherwise, with the Planck 2018 value Ω_Λ = 0.6847: if it lies outside I95, **excluded by the measured angle**.
* Otherwise, if the half-width of I68 is at most 0.1 and Ω_Λ(60°) under (B) and under (C) each differ from (A) by at most 0.1: **predicts the fraction**.
* Otherwise: **consistent with the measured angle, and not a prediction of the fraction**.

Item 4 is reported whatever the verdict.

### Method and checks

Main run: SciPy quadrature and root finding at relative tolerance 10⁻¹⁰. Independent check: a separate implementation in mpmath at 30 digits, with the closed form η = 2√x ₂F₁(1/6, 1/2; 7/6; −x³), x³ = a³Ω_Λ/Ω_m, where Ω_r = 0, and Gauss–Legendre quadrature in another variable where it is not. Agreement required: 10⁻⁷ in a_§ and χ_§ for (A), (B), (C) at every judged point, 10⁻⁵ for (A′) and (A″). The root of sinh 2T = 4T is enclosed by interval arithmetic. Lean with a fresh build, a separate kernel replay and a missing-theorem control, as in the earlier units. Any change of method is posted here as an amendment before the run it concerns.

### Data

The Planck 2018 value of Ω_Λ (0.6847 ± 0.0073) only places the interval of item 2. The angles are the published numbers of G20 and CG22; I do not analyse sky maps. Euclid and DESI data are not used. Research files under `research/imagined-cosmos` only; a new census row if the result stands; no existing row, tolerance or claim changes.

### Hand estimates made before posting

* Item 1, from a series in T at Ω_r = 0: a_§ ≈ 0.937 (uncertain by about 0.01); radiation moves it by less than 0.01. χ_CMB ≈ 3.14, χ_§ ≈ 3.15, χ_0 ≈ 3.22, θ_§ ≈ 57.5°. I expect P to pass and the Ω_r = 0 statement (0.86 and 3.081) to fail.
* Item 2, at Ω_r = 0: θ_§ ≈ 87°, 77°, 71°, 67°, 63.5° for Ω_Λ = 0.1 to 0.5, 58° at 0.69, 55° at 0.8, 52° at 0.9, 41.5° in the limit. So 57° to 63° corresponds to about 0.73 down to 0.51, with 0.62 at 60°; I68 is about 0.22 to 0.74 with 0.43 at the centre; I95 about 0.11 to 0.96.
* Item 3: fraction at entry about 0.647 (A), 0.524 (B), 0.634 (C); a_§ about 0.937, 0.79, 0.920; Ω_Λ(60°) about 0.62, 0.50, 0.61.
* Item 4(b): T ≈ 1.0887, fraction 0.634, Λt_§² ≈ 1.58.
* Item 5: no estimate of the numbers; I expect a larger a_§ than under (A), because the factor lowers the weight of late times.
* Expected verdict: consistent with the measured angle, and not a prediction of the fraction.

### Prior work

52 distinct papers cite the two papers, the 2019 preprint (arXiv:1904.08218) and two follow-ups (titles read). I read the citing passages of Stenflo (arXiv:2010.07743), Gogberashvili (arXiv:2301.04334), García-Bellido and Espinosa-Portales (arXiv:2106.16014), Fosalba and Gaztañaga (arXiv:2011.00910), CG22, and the two papers of Sobral Blanco and Lombriser. None recomputes eq. 22 or tests the value; one may exist where I did not look.

### Not tested

The inhomogeneous region beyond the boundary, the later black-hole-universe reading of the same boundary, and the horizons reported in parameter maps (Fosalba and Gaztañaga 2021). The project has not solved dark energy.

## Amendment 1, posted 21:04:42 UTC

*Amendment 1 to the registration of `COSMOS-ZERO-ACTION-BOUNDARY-20261201`: method, before the first run*

Posted before any numerical code of this unit has run. What exists: three Python scripts, never executed, and the Lean module, which I compiled on the worker while writing it (two failures, on a library file that is not built there and on an unknown lemma name, then a clean compile). The question, the items, the tolerances and the verdict rule of the registration stand. This fixes how the numbers are computed and settles three points the registration left open.

### 1. Main run: differential equations in place of nested quadrature

The registration says "SciPy quadrature and root finding at relative tolerance 10⁻¹⁰". The measures need η inside the integral, so the main run integrates one system in s = √a with SciPy's DOP853 (relative tolerance 10⁻¹², absolute 10⁻¹⁶): dη/ds = 2/√(Ω_r/s² + Ω_m + Ω_Λ s⁶), and with it the two integrals N and D of each of (A), (B), (C), so that the rule reads N − Ω_Λ D = 0. The entry point is the downward zero found by the integrator, refined by Newton steps on integrations that end at the trial point. χ_0, χ_CMB and a comparison value of χ_§ come from adaptive quadrature (relative 10⁻¹²). The grid is Ω_Λ = 0.02, 0.04, …, 0.98; Ω_Λ(θ) is found by Brent's method to 10⁻¹² on the grid's monotone branch through 0.70.

### 2. Intervals that reach the end of the grid

If an end of I68 or I95 lies beyond the branch, the interval is cut there and the result says so. A cut I95 still decides whether 0.6847 lies inside it. A cut I68 cannot support "predicts the fraction".

### 3. "Its limit as Ω_Λ → 1" (item 2)

With a_* fixed the angle has no such limit: χ_CMB = η(1) − η(a_*) shrinks once the boundary is entered before a_*. I report instead (i) the angle at Ω_Λ = 0.95, 0.98, 0.99, 0.995 with radiation and at 0.9, 0.99, 0.999, 0.9999 without, and (ii) the pure number to which χ_§/χ_0 tends without radiation, which is what my 41.5° was.

Hand estimate made after the registration, without radiation: 51.9°, 47.4°, 46.4°, 47.0° at those four values, a minimum near 46°. So 47.5°, two standard deviations below CG22's angle, is reached near 0.99 if at all. My registered estimate of 0.96 for the upper end of I95 assumed a fall towards 41.5° and is too low; I now expect that end at or beyond the end of the grid. I have no estimate with radiation at these values.

### 4. G21's formula (item 5)

(A′) oscillates without limit as a → 0. Below a cut the factor 1 − cos(χ_§/η) is replaced by its mean, 1. The factor lies between 0 and 2, so the size of the replaced part bounds the error; the bound is reported. The scan over a_§ from 0.30 to 3.00 in steps of 0.01 uses the cut a = 10⁻⁴, and each root is then refined with the cut a = 10⁻⁵. Two roots closer together than 0.01 would be missed. (A″) is twice the (A) integrals up to the point where η = χ_§/π, plus the printed factor from there on.

### 5. Independent check

A separate script in mpmath at 30 digits that shares no code with the main run.

* Without radiation: η from the hypergeometric closed form. The entry point of each measure is then a pure number x = a_§/a_Λ, with a_Λ³ = Ω_m/Ω_Λ, found from integrals in √x.
* With radiation: composite Gauss–Legendre quadrature, 24 nodes per panel, in v = √(Ω_r + Ω_m a), with η at each node from a second rule, and the entry point by Newton's iteration on the upper limit. The script also tests this quadrature against the closed form at Ω_r = 0.
* Compared with the main run: a_§, χ_§, χ_0 and χ_CMB to 10⁻⁷ in every universe of item 1, for all three measures; the angle to 10⁻⁵ degrees, which is what 10⁻⁷ in χ allows, on the whole grid for (A), (B), (C), at each Ω_Λ(θ) the main run finds, and at the values of point 3; the three pure fractions to 10⁻⁷; item 4(b) to 10⁻¹².
* (A′) and (A″): for each root of the main run, the check's own integral, with its cut at a = 3 × 10⁻⁵ and panels that follow the phase, must change sign between a_§ − 10⁻⁵ and a_§ + 10⁻⁵ and exceed the bound of the cut at both points.
* The root of sinh 2T = 4T is enclosed between two decimals 2 × 10⁻²⁵ apart by interval arithmetic.

### 6. Exact statements (item 4)

Lean module `ZeroActionBoundary`, 21 theorems. (a) `expansion_flux_split`, `ricci_integral_split`, `matter_era_terms`. (b) `flat_solution_derivative`, `flat_solution_friedmann`, `flat_acceleration`, `flat_ricci_integrand`, `ball_integrand`, `ballPrimitive_derivative`, `ball_condition_integral`, `ball_condition_iff`, `root_unique_aux`, `root_unique`, `root_exists`, `entry_fraction`, `entry_time`. (c) `action_density_minus_rho`, `action_density_pressure`, `zero_action_minus_rho`, `zero_action_pressure`. (d) `vacuum_cancels`.

Existence and uniqueness of the positive root are both proved in Lean: uniqueness by Rolle's theorem applied twice, existence by the intermediate value theorem between T = 1/2 and T = 3/2. The registration's fallback to interval arithmetic for uniqueness is therefore not used. A SymPy script rederives (a) to (d) from the metric and checks the changes of variable that the two numerical scripts use.

### 7. Reported in addition, outside the verdict

The angle at Ω_Λ = 0.1 to 0.9 without radiation, because my registered hand estimates were made there. The entry point under (C) at Ω_m = 0.315, to compare with the collapse epoch 0.9273 of the previous unit, whose condition is the same equation sinh 2x = 4x.

If a script stops on a programming error I correct it and say so in the result. Any change of method is posted here first.

## Amendment 2, posted 21:13:23 UTC

*Amendment 2 to the registration of `COSMOS-ZERO-ACTION-BOUNDARY-20261201`: item 4(a), before the first run*

No numerical or symbolic script of this unit has run. The launch of 21:05 UTC was not delivered: the research worker and its neighbour dropped out of SSM at about 20:45 UTC and have not returned. The run starts when the worker is back.

**What I correct.** Item 4(a) of the registration ends: "it is not a boundary term". As written that is wrong, and I found it by re-reading G21 between its eqs. 13 and 14, not from any result. G21's eq. 13 is an identity. The field g^μ = (0, (ä/a) x^i) of its eqs. 10 to 12 has ∇_μ g^μ = 3ä/a = R⁰₀, and by Gauss's theorem the integral of R⁰₀ over the history of a comoving ball equals the flux of g through the ball's wall, for every expansion history. The integral is a boundary term, on the timelike wall.

**What the identity of 4(a) does show.** G21 then evaluates the boundary term on the time slices only: "Eq. 13 reduces to two volume dV₀ integrals at constant t over g⁰. But g⁰ = 0 for a comoving observer and we then have S^on-sh = 0", with the wall set to zero as a term at spatial infinity. On the time slices the integral is not a boundary term: R⁰₀ = ∇_μ(θ u^μ) − (2/3)θ², with θ = 3ȧ/a the expansion, which is the registered a²a″ = (a²a′)′ − 2aa′². The slices carry the flux of the expansion, and a bulk term of fixed sign remains.

**Item 4(a) now reads.**

* (a1) Unchanged: for any expansion history, a²a″ = (a²a′)′ − 2aa′²; in a matter era the three terms are −2/9, +2/3 and −8/9 per unit time.
* (a2) Added: the flux of g through the wall of a comoving ball of radius X is its comoving volume, (4/3)πX³, times 3a²ä. The wall term that G21 sets to zero is therefore the whole integral. In a matter era it is −2/3 of the comoving volume per unit time, and no boundary at any distance makes it vanish: by Gauss's law a term of this kind is the enclosed active mass.

Lean: one more theorem, `wall_flux`, so the module has 22. SymPy: three more identities (the covariant divergence of g from the metric, the wall flux, Gauss's law for a point mass). The items, tolerances and the verdict rule are otherwise as registered and as amended in Amendment 1.

## Amendment 3, posted 21:30:44 UTC

*Amendment 3 to the registration of `COSMOS-ZERO-ACTION-BOUNDARY-20261201`: one desk correction, before the first run*

No numerical or symbolic script of this unit has run. The research worker has been unreachable since about 20:45 UTC, and the run starts when it is back. While waiting I re-read the three scripts line by line and ran a static check of names and call signatures over them (text analysis only, nothing imported or executed; the check reports the faults planted in a control file). The static check found nothing. The reading found one fault.

**The fault.** Two scripts test the closed form of the conformal time, h(x) = 2√x ₂F₁(1/6, 1/2; 7/6; −x³), against a quadrature of ∫ dy/√(y(1 + y³)) taken from y = 0: the identities script at three points with a threshold of 10⁻²⁰ and for h(∞) with 10⁻¹⁸, and the check script for h(∞) with 10⁻¹⁸ in its internal test. mpmath's tanh–sinh rule leaves out the piece of the integral between the end point and its nearest node. For an inverse square root that piece is not small: the mpmath manual shows 1.99999999946942 for ∫₀¹ dx/√x at 15 digits, an error of 5 × 10⁻¹⁰, and the error scales as the square root of the resolution, which puts it near 2 × 10⁻¹⁷ at the 30 digits used here. That is my estimate; I have not run it. With it, the identities script stops at that line and the check script reports that its internal checks do not hold.

**The correction.** Both scripts now take the same integral in u = √y, where it reads ∫ 2 du/√(1 + u⁶) and has no singularity. The thresholds are unchanged. Three lines change in the identities script and one in the check script.

**What does not change.** The main script, the items, the tolerances, the verdict rule, and every comparison between the main run and the check.

**The files that will run** (SHA-256):

    43c2d8a5636746e26a34aac7a8b6ed7f797a96d8ae9dfbc101b6cd60a89f8630  python/zero_action_boundary.py
    3bcdcfd176105c23e0b73d7e879621b16a13a77e0e14f3859b3d172468f471c5  python/zero_action_boundary_checks.py
    d043ba7f25700c2280f10fc26c4daefd2aae748c9e5e0f5ff4c1d1d9fcdd03cd  python/zero_action_boundary_identities.py
    e2f4e35889800409e95c82be428bb85e24bc2eec729ad104d5c0388d01bf1854  lean/ZeroActionBoundary.lean
    4dba37df2371f324d510017bd1006de74ea91407885856710468c363e486055c  scripts/zero_action_boundary_replay.sh

The Lean module in this state, with the theorem added in Amendment 2, has not been compiled; the version before that addition compiled cleanly. If a file has to change again before or after the first run, the result says so and names the change.

## Amendment 4, posted 21:57:03 UTC

*Amendment 4 to the registration of `COSMOS-ZERO-ACTION-BOUNDARY-20261201`: one added item and one guard, before the first run*

No numerical or symbolic script of this unit has run. The research worker has been unreachable since about 20:45 UTC, and the run starts when it is back.

**Why.** At 21:37 UTC I read an earlier preprint of the same proposal: Gaztañaga, "Homogeneity and the causal boundary", arXiv:1911.13199 (November 2019). I had downloaded it at 20:18 UTC with the other papers, before the registration, and had not read it. It evaluates the same rule with one more factor in the measure. Its eq. 25 weights the light-cone integral by χ² a³ (1 − a²χ²H²), where the published paper (G20, eq. 22) has χ² a³. For Ω_Λ = 0.69 ± 0.01 and Ω_r = 4.2 × 10⁻⁵ it reports χ_§ = 3.034 ± 0.004 and a_§ = 0.85 ± 0.003, with χ_0 = 3.200; "If we set Ω_r = 0 we find a_§ = 0.86 and χ_§ = 3.081"; without the factor, "χ_§ = 3.138 and a_§ = 0.94"; θ_§ ≃ 56 to 62 degrees for Ω_Λ = 0.7 to 0.5; and, from θ_§ ≃ 60 ± 2 degrees, Ω_Λ = 0.6 ± 0.1.

Two things follow for this unit.

1. The sentence about Ω_r = 0 is the one item 1 tests against G20's own eq. 22, and I registered it as likely to fail there. It stands in this preprint in the same words and with the same numbers, and there it belongs to the other form of the rule. I do not find it in the first preprint (arXiv:1904.08218, in the version I have), which has the form of eq. 22 and its central values, 3.149 and 0.933.
2. The author's two forms of the measure give two central values from the same angle, 0.6 and 0.7. That bears on item 3.

**Item 6 (added): the form of arXiv:1911.13199, measure (H).** The weight per unit η is η² a³ (a²E²η² − 1). On the cone r = aη, so the preprint's factor is 1 − a²E²η²; it is −3 in a matter era and 0 in a radiation era, and reversing the sign of the weight does not change the ratio in the rule.

* (a) a_§, χ_§ and θ_§ at Ω_Λ = 0.68, 0.69, 0.70 with radiation, and at 0.69 without. The preprint's numbers are *reproduced* if at 0.69 with radiation |a_§ − 0.85| ≤ 0.01 and |χ_§ − 3.034| ≤ 0.03.
* (b) The sentence about Ω_r = 0 *holds under (H)* if at 0.69 without radiation |a_§ − 0.86| ≤ 0.01 and |χ_§ − 3.081| ≤ 0.03. Item 1 judges the same sentence under (A) with the same tolerances.
* (c) Reported, not judged: (A) and (H) at the Planck value 0.6847, with and without radiation, and χ_0 there; θ_§ under (H) on the grid of item 2, with its values at 0.5 and 0.7 against the published 62° and 56°; Ω_Λ under (H) at 58°, 60° and 62° against the published 0.6 ± 0.1; the fraction at entry without radiation, a pure number; and the published pair without the factor (3.138 and 0.94) against measure (A) at 0.69.

Item 6 does not enter the verdict. The verdict rule and its three measures (A), (B), (C) stay as registered.

**Hand estimates for item 6, made before posting.** Simpson's rule by hand on the pure-number form, about 15 points; no script has run.

* Entry at x = a_§/a_Λ ≈ 1.112, good to a few parts in a thousand at best; fraction at entry ≈ 0.58.
* At Ω_Λ = 0.69: a_§ ≈ 0.852 and χ_§ ≈ 3.094 without radiation; a_§ ≈ 0.850, χ_§ ≈ 3.051 and θ_§ ≈ 55.6° with it. So I expect (a) to pass, with χ_§ high by about 0.017. In (b) a_§ sits close to the limit (0.852 against 0.86), and I cannot call it.
* At the Planck value 0.6847 without radiation: a_§ ≈ 0.859 and χ_§ ≈ 3.081, the published pair. With radiation χ_0 ≈ 3.198, against the published 3.200. My reading, which (c) tests: the numbers of the form with the factor, and the χ_0 and the Ω_r = 0 sentence that G20 shares with it, were computed near Ω_Λ = 0.685, and G20's own a_§ and χ_§ at 0.69.
* θ_§ under (H) ≈ 61.0° at 0.5 and 55.3° at 0.7; Ω_Λ ≈ 0.61, 0.54 and 0.46 at 58°, 60° and 62°. Under (A) the registered estimate at 60° is 0.62.

**Method.** The main run carries two more integrals, N and D under (H), in the same system of differential equations. The factor is computed as a²E²η² − 1 with a²E² = 4/(q²a) and q = dη/d√a. The independent check computes (H) by its own two routes: without radiation, the pure-number integral in u = √(a/a_Λ) with weight h²((1 + u⁶)h²/u² − 1); with radiation, the Gauss–Legendre quadrature in v. It compares every number of item 6 with the main run at the registered tolerances (10⁻⁷ in a_§ and χ_§, 10⁻⁵ degrees in θ_§) and adds (H) to its internal test of the quadrature against the closed form. The SymPy script gains four identities: the two forms of a²E² used, and the values −3 and 0 of the factor in the matter and radiation eras. The Lean module does not change.

**A guard on the entry point, all measures.** The main run finds an entry as a sign change of N − Ω_Λ D from positive to negative along the integration. In the first steps every integral is far below the absolute tolerance of 10⁻¹⁶, so its sign is not controlled there, and at early times the added factor is a difference of nearly equal numbers. A sign change at √a ≤ 0.05 is therefore not accepted as an entry, and the integration is extended until each measure has one above that. Every entry point of this unit lies at √a > 0.2, so the guard cannot move a result.

**What does not change.** Items 1 to 5, their tolerances, the verdict rule, the Lean module and its replay script. The main system now has nine components where it had seven, so the solver's steps differ from the ones the files of Amendment 3 would have taken. No run exists under either.

**The files that will run** (SHA-256). The first three replace those of Amendment 3:

    fa2c9ca0368c952a0f0d15b83b9749afb9bba99e7927516d1d52ed87e3106384  python/zero_action_boundary.py
    d01520241fee42080f687fb195eac8d23d9ed804bdbb1eac883bebef0bc09316  python/zero_action_boundary_checks.py
    c3ebe7cb8dc4c1e900a101efa9f63fcd98e1d2461f967860ac4d2f8dd331f2cd  python/zero_action_boundary_identities.py
    e2f4e35889800409e95c82be428bb85e24bc2eec729ad104d5c0388d01bf1854  lean/ZeroActionBoundary.lean
    4dba37df2371f324d510017bd1006de74ea91407885856710468c363e486055c  scripts/zero_action_boundary_replay.sh

The files of Amendment 3 are commit 1df23e55 on the unit's branch. This state is committed before the run as well. If a file has to change again before or after the first run, the result says so and names the change.
