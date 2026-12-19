# Does friction on granular spacetime give the observed dark energy for a coupling of order one?

Registered protocol: [DIFFUSION-ESTIMATE-PROTOCOL.md](DIFFUSION-ESTIMATE-PROTOCOL.md), with one amendment, posted before the run it concerns. The founder chose this unit on 2026-12-01. It does not predict the observed acceleration scale: the coupling α of the proposal is a free number, so the test can show what coupling the mechanism needs and cannot confirm the mechanism.

## Result

Perez and Sudarsky (arXiv:1711.05183, Phys. Rev. Lett. 122, 221302) propose that massive spinning particles feel a friction on a granular spacetime, u·∇u^ν = α (m/m_p²) sign(s·ξ) R s^ν, and that in unimodular gravity the energy they lose appears as a cosmological term. The loss is largest when the particles of the standard model acquire their masses, at the electroweak transition. The letter estimates Λ ≈ 4αΛ_obs for a transition at 100 GeV and concludes that a coupling of order one gives the observed dark energy. It calls this "an order of magnitude estimate" and adds that the details of the transition "are not expected to modify our result in essential ways".

**The same model, with the approximations of the estimate removed one at a time, gives 1,549 times the observed value for a coupling of one. The mechanism needs α = 6.5 × 10⁻⁴, and between 5.2 × 10⁻⁴ and 9.7 × 10⁻⁴ over the 36 registered combinations of inputs. By the registered rule the verdict is: the coincidence is lost.**

| Step | What changes | Λ/(αΛ_obs) | Factor | α that gives Λ_obs |
| --- | --- | --- | --- | --- |
| 0 | The letter's closed form: T_ew = 100 GeV, top quark, cut at T_end, 7% added for the gauge bosons | 3.69 | | 0.27 |
| 1 | No cut; exact thermal factors; top quark alone | 467 | × 135 | 2.1 × 10⁻³ |
| 2 | The measured crossover temperature, 159.5 GeV | 4,150 | × 8.9 | 2.4 × 10⁻⁴ |
| 3 | All massive particles of the standard model | 9,543 | × 2.3 | 1.0 × 10⁻⁴ |
| 4 | Curvature and expansion from the tabulated equation of state | 19,467 | × 2.0 | 5.1 × 10⁻⁵ |
| 5 | Normalized average over spin directions: the complete evaluation | 1,549 | ÷ 4π | 6.5 × 10⁻⁴ |

1. **The letter's number is reproduced, and only with its cut.** Its closed form gives 3.45 for the top quark and 3.69 with its 7% for the gauge bosons, against the printed "about 4". The integrator, given the letter's approximations, returns the closed form to 2 × 10⁻¹³.
2. **The cut carries the estimate.** The letter integrates from the transition down to T_end, where 2m_t(T_end) = T_end. With m_t(T)² = m_t²(1 − T²/T_ew²) that is T_end = 0.961 T_ew (Lean `cut_location`): the first 4% of the cooling. The integral of eq. 14 is ε = 2.22 × 10⁻⁴ with the cut and 8/35 without it (Lean `cut_integral`, `uncut_value`), 1,028 times more. The letter places the cut "when the top quark's abundance decreases dramatically". At that temperature the top's mass is half the temperature and the top is still relativistic; its abundance falls only once the temperature is well below its mass. Without the cut the letter's massless factors no longer hold at low temperature. With the exact Fermi–Dirac factors, which let the top die out as it cools, the integral is 135 times the letter's top-quark value.
3. **The measured crossover.** Lattice simulations place the electroweak crossover at 159.5 ± 1.5 GeV, not 100 GeV. This raises the result 8.9-fold: 4.1 from the T_ew³ of eq. 13, the rest mainly because the top is lighter relative to the temperature throughout the cooling. Outside the registered steps, by plain arithmetic: the letter's closed form as printed, with its cut and its 7%, gives 164 to 169 at 159.5 GeV (the range covers the two top masses and values of g* used here), a coupling of 0.006. The letter's Figure 1 shows the coupling it needs as a function of the transition temperature.
4. **The other particles.** With W, Z, bottom, charm and tau in the friction sum, and these and the Higgs boson in the trace, the result is 2.3 times that of the top alone, where the letter's footnote adds 7%. The footnote counts the term quadratic in the bosons, (3/4)²(1/2)⁴ × 2; in the same counting the two cross terms, the bosons' friction with the top's trace and the top's friction with the bosons' trace, add 56%. In the complete evaluation the top carries 64.3% of the friction, the W 21.9%, the Z 13.7% and the three light fermions 0.06% together.
5. **The curvature does not vanish at the crossover.** The ideal-gas trace of the massive particles vanishes there because the masses do. The scalar curvature is fixed by e − 3p of the whole plasma, which also contains the potential energy of the Higgs field relative to today's vacuum. In mean field the two add to λv₀⁴T²/T₀², against λv₀⁴(T²/T₀²)(1 − T²/T₀²) for the gas alone (Lean `mean_field_total_trace`, `mean_field_gas_trace`). The tabulated equation of state of the standard model has (e − 3p)/T⁴ = 0.72 at 159.5 GeV, 0.70 at 150 GeV, 0.76 at 125.7 GeV, 1.00 at 100 GeV and 1.20 at 60 GeV. Taking curvature and expansion rate from the table doubles the result.
6. **The average over spin directions.** For an isotropic spin the mean of |cos θ| is 1/2 (Lean `spin_average`). The letter's eq. 7 is a ratio of two integrals over the same measure, so it is this normalized average, which gives |s|T/m; the letter's next line has 4π|s|T/m. A Monte Carlo of the letter's own eq. 2, with 10⁶ particles per point, agrees with the normalized average within 1.5 standard errors at all six points and lies more than 18,000 standard errors from 4π times it. This is my reading of the letter's measure and I may be misreading its convention. Step 4 keeps the printed factor; the verdict with it is the same, with α = 5.1 × 10⁻⁵.
7. **Where the integral comes from.** 11.5% comes from above the letter's cut (144.8 GeV for a crossover at 159.5 GeV), 29.5% from between the cut and 125.7 GeV, and 59.0% from below. Half of it comes from above 119.9 GeV and nine tenths from above 85.2 GeV. The part above the letter's own cut is by itself 178 times the observed value.
8. **Uncertainty.** All 36 combinations give the same wording. Changing one input at a time moves Λ/(αΛ_obs) from 1,549 to: 1,482 and 1,619 for a crossover at 158.0 and 161.0 GeV; 1,849 and 1,315 for mass profiles m² ∝ (1 − T²/T_c²)^q with q = 0.8 and 1.2; 1,371 with the trace held at its 125.7 GeV value below that temperature, where the table joins two calculations; 1,462 with the top's MS-bar mass, 162.5 GeV. The extremes are 1,029 and 1,933.

## What this means

The letter's agreement between a coupling of order one and the observed dark energy comes from where its integral is cut, from a transition temperature of 100 GeV, from keeping the top quark alone and from a curvature that vanishes at the transition; the printed 4π works in the opposite direction. Evaluated in full, the same model with α = 1 gives about 1,500 times too much dark energy. The mechanism is not excluded by this. Its coupling is a free number, and α near 6 × 10⁻⁴ gives the observed value. What is lost is the argument that made the proposal a candidate explanation of the size of dark energy: that no small number has to be put in. A number of order 10⁻³ has to be put in, and the proposal has no account of it. The proposal keeps a weaker point: the electroweak and Planck scales alone bring it within about three orders of magnitude of the observed value.

The friction law, the assumption of thermal equilibrium and the choice Λ₀ = 0 are the letter's and were not tested. The result depends on reading "mass" in the law as the mass given by the Higgs field; with thermal masses the integral would be dominated by the highest temperature reached. The project has not solved dark energy, and this unit does not change that.

## Prior work

* Perez and Sudarsky (arXiv:1711.05183): the proposal and the estimate, eqs. 10 to 15.
* Perez, Sudarsky and Bjorken (arXiv:1804.07162) quote the fit "for α ≈ 1 and T_ew ≈ 100 GeV". Landau, Benetti, Perez and Sudarsky (arXiv:2211.07424) restate eq. 13 unchanged.
* D'Onofrio and Rummukainen (arXiv:1508.07161, Phys. Rev. D 93, 025003): the crossover at 159.5 ± 1.5 GeV. Laine and Meyer (arXiv:1503.04935, JCAP 07 (2015) 035): the equation of state of the standard model across the crossover, with the table used here.
* I listed the 81 papers that cite the letter (INSPIRE, 2026-12-01), read six abstracts, and searched the full text of the essay and of nine citing papers for the electroweak integral. None repeats it without the cut, with the measured crossover or with the full equation of state. Such a calculation may exist where I did not look. My earlier screen of new ideas had missed the letter itself.

## Deviations from the registration

1. A first run started at 18:28:31 UTC and stopped within one second, before any registered number was computed: the identity script failed on statement (a) because the integration variable had been declared positive, and the main script stopped at a self-check while loading the table. The log is kept as `results/diffusion-estimate-stopped-run.log`. The amendment was posted before the second start.
2. The amendment corrects my description of the table (its first gap is 109.95 to 125.33 GeV; the registered split point 125.7 GeV is the row at 125.667 GeV), states that steps 1 and 2 are the top quark alone without the letter's 7%, and fixes numerical details.
3. My hand estimates, disclosed in the registration, were low for the first steps: 340 against 467 for step 1, 3,300 against 4,150 for step 2, and 7,000 to 8,000 against 9,543 for step 3. Steps 4 and 5 fell inside the disclosed ranges (12,000 to 30,000; 1,000 to 2,500), as did the coupling (4 × 10⁻⁴ to 10⁻³) and the expected verdict.
4. SymPy did not reduce the four massless thermal integrals to closed form; each was compared with its stated value to 35 digits instead.
5. The Lean module has two helper derivatives and two statements beyond the registered five (`uncut_value`, `mean_field_minimum`). Its first build failed on `import Mathlib`, which is not built on the worker, and its second was stopped by a linter warning on a redundant tactic. The statements were the same in all three builds.
6. The Monte Carlo also reports its distance from 4π times the normalized average, which was not registered.
7. Two remarks in the result are plain arithmetic outside the registered steps and are marked as such: the letter's closed form evaluated at 159.5 GeV, and the count of the cross terms in its footnote.

## Verification

* Lean 4.36.0 with Mathlib, `lean/DiffusionEstimate.lean` (SHA-256 f8125288074505ba9f750bdc889fbba42839082d17cc2fddfacf71a1861cfc2c): fresh build, separate kernel replay and missing-theorem control passed. Eleven declarations, axioms `propext`, `Classical.choice`, `Quot.sound` only: `negHalfSq_derivative`, `halfSq_derivative`, `spin_average`, `cutPrimitive_derivative`, `cut_integral`, `uncut_value`, `cut_location`, `prefactor`, `mean_field_minimum`, `mean_field_gas_trace`, `mean_field_total_trace`.
* `python/diffusion_estimate_identities.py`: SymPy rederives 26 identities without reading the Lean module, among them eq. 13 from eqs. 10 to 12, the working formula of the protocol reduced to the integrand of eq. 13 with the letter's inputs, and the conservation of u·u, s·u and s·s under eqs. 1 and 3.
* `python/diffusion_estimate_checks.py`: the thermal integrals by quadrature and by their Bessel-function and exponential series agree to 1.5 × 10⁻¹⁴ (registered tolerance 10⁻⁹). The Monte Carlo of eq. 2 is within 1.51 standard errors of the normalized average at m/T = 0.1, 1 and 3 for both statistics (tolerance 4). The integral of step 5 as an ODE in ln a, with thermal factors from the series, gives 1549.11982 against 1549.11982 by quadrature, a relative difference of 3.6 × 10⁻¹¹ (tolerance 10⁻⁶).
* `python/diffusion_estimate.py`: 12,622 quadrature pieces, no warning, largest relative error estimate 1.2 × 10⁻¹⁴.

Reproduce, inside the pinned environment:

    curl -sL -o standardmodel.dat http://laine.itp.unibe.ch/eos15/standardmodel.dat
    python3 verification/python/diffusion_estimate.py standardmodel.dat verification/results/diffusion-estimate.json
    python3 verification/python/diffusion_estimate_checks.py standardmodel.dat verification/results/diffusion-estimate.json verification/results/diffusion-estimate-checks.json
    python3 verification/python/diffusion_estimate_identities.py
    (cd tool/mathlib && lake env bash verification/scripts/diffusion_estimate_replay.sh)

Data: Λ_obs from the Planck 2018 parameters (Ω_Λ = 0.6847, H₀ = 67.36 km/s/Mpc). The equation-of-state table is a third-party file and is not stored here; the main script refuses any file whose SHA-256 is not 457f9beba66f4e4442d012e37eb30506ed018cfada609017e101d691243e64e3. Euclid and DESI data were not used. Scope: flat FLRW, thermal equilibrium, standard-model particles, Higgs-given masses with a mean-field profile, Λ₀ = 0.
