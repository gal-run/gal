### Does friction on granular spacetime give the observed dark energy for a coupling of order one?

Registered before any code, proof build or numerical run. The founder chose on 2026-12-01 to test the diffusion estimate of Perez and Sudarsky (arXiv:1711.05183, Phys. Rev. Lett. 122, 221302).

**The proposal.** In unimodular gravity what matter loses appears as a cosmological term, Λ = Λ₀ + ∫J with J_ν = 8πG ∇^μT_μν (their eq. 5). The loss comes from a force on massive spinning particles, u·∇u^ν = α (m/m_p²) sign(s·ξ) R s^ν (eq. 1): α is a free dimensionless coupling, R the scalar curvature, ξ the cosmic rest frame. A particle then loses energy at the rate α (m²/m_p²) |s·ξ| R (eq. 2). With Λ₀ = 0, the standard model, thermal equilibrium and the top quark alone, the letter obtains (eqs. 10 to 14)

    Λ ≈ 16α √(5π³/g*) · m_t⁴ T_ew³ / (m_p⁵ħ²) · ε(T_ew),      ε = (3/T_ew³) ∫ (1 − T²/T_ew²)² T² dT  from T_end to T_ew,

with m_t²(T) = m_t²(1 − T²/T_ew²) and the integral cut at T_end, where 2m_t(T_end) = T_end. It concludes Λ ≈ 4αΛ_obs for T_ew ≈ 100 GeV (eq. 15) and calls this an order of magnitude estimate.

**Prior work, read before registering.** The 2018 essay with Bjorken (arXiv:1804.07162) quotes α ≈ 1 at 100 GeV. Landau, Benetti, Perez and Sudarsky (arXiv:2211.07424) restate eq. 13 unchanged. I listed the 81 papers that cite the letter (INSPIRE, 2026-12-01), read six abstracts, and searched the full text of the essay and of nine citing papers for the electroweak integral (arXiv:1911.06059, 2001.07536, 2007.01111, 2104.08881, 2211.07424, 2405.12534, 2506.15413, 2607.03272, 2611.37994). None repeats the integral without the cut, with the measured crossover, or with the full equation of state. Such a calculation may exist where I did not look.

**What is tested.** The same model (eqs. 1, 2 and 5, flat FLRW, thermal equilibrium, Λ₀ = 0, standard-model particles), with the approximations of eqs. 8 to 14 removed one at a time. Species i has g_i states, spin |s_i|, mass m_i(T) and equilibrium number density n_i. The energy density lost per unit time is α (R/m_p²) K with K = Σ_i |s_i| m_i² n_i ⟨p/E⟩_i ⟨|cos θ|⟩, and Λ̇ = 8πG α (R/m_p²) K with R = 8πG (e − 3p). With ħ = c = 1:

    Λ = α · (16N/m_p⁵) ∫ dT · T⁴ Δ(T) · Σ_i |s_i| g_i m_i(T)² I_i(m_i/T) / (3 c_s² √(8π ε_e/3)),
    I(y) = ∫₀^∞ x³ dx / (√(x²+y²) (exp√(x²+y²) ± 1)),

where Δ = (e − 3p)/T⁴, ε_e = e/T⁴, c_s² is the speed of sound squared (dt = −dT/(3c_s²TH)), and N = 1 for the normalized spin average ⟨|cos θ|⟩ = 1/2.

**Steps.** Each is reported as Λ/(αΛ_obs) and as the coupling α_fit that would give Λ_obs.
0. The letter's closed form (eqs. 13 and 14): T_ew = 100 GeV and g* = 100 as in the letter, m_t = 173 GeV (not stated there), cut at T_end, top only, then ×1.07 for the gauge bosons (its footnote 5). Counted as reproduced if the result lies within a factor 1.5 of 4.
1. No cut. The top's trace (ρ − 3P) and its flux factor with exact Fermi–Dirac integrals at mass m_t(T), integrated from T_ew down to 1 GeV. Other inputs as in step 0, with the letter's normalization N = 4π (disclosure 2). The letter mixes a Fermi–Dirac factor (eq. 12) with a Boltzmann one (eq. 8); this step uses Fermi–Dirac throughout, a change of about 10%.
2. T_ew = 159.5 GeV, the crossover temperature measured on the lattice (D'Onofrio and Rummukainen, Phys. Rev. D 93, 025003), with g* = 106.75 and m_t = 172.57 GeV.
3. All massive standard-model particles. Friction sum: t, b, c, τ (spin ħ/2; g = 12, 12, 12, 4) and W, Z (spin ħ; g = 6, 3). Ideal-gas trace: these and the Higgs boson. Masses m_i(T) = m_i (1 − T²/T_c²)^(1/2).
4. Curvature and expansion from the tabulated standard-model equation of state of Laine and Meyer (JCAP 07 (2015) 035; file standardmodel.dat from laine.itp.unibe.ch/eos15, sha256 457f9beba66f4e4442d012e37eb30506ed018cfada609017e101d691243e64e3): Δ = e/T⁴ − 3p/T⁴, H from e, dt/dT from c_s². The table sets the pressure to zero at T = 0, so its Δ contains the vacuum energy of the Higgs field relative to today's vacuum and the radiative corrections; the ideal-gas trace has neither. Linear interpolation in T, also across the table's two gaps (110 to 125.7 GeV and 269.7 to 292 GeV).
5. Normalized spin average, N = 1 (disclosure 2). This step is the complete evaluation.

**Uncertainty of step 5.** 36 combinations, all reported; the central value takes the first entry of each. T_c = 159.5, 158.0, 161.0 GeV. Profile m_i² ∝ (1 − T²/T_c²)^q with q = 1, 0.8, 1.2 (I could not obtain the lattice condensate in numerical form; this bracket is my choice). Equation of state below 125.7 GeV: the table as it is, or Δ held at its 125.7 GeV value (the table joins two calculations there, and they differ). Top mass 172.57 GeV (pole) or 162.5 GeV (MS-bar). Fixed: m_W 80.369, m_Z 91.188, m_H 125.20, m_b 4.18, m_c 1.27, m_τ 1.777 GeV; m_p = 1.220890 × 10¹⁹ GeV; Λ_obs = 3Ω_ΛH₀²/c² with Ω_Λ = 0.6847 and H₀ = 67.36 km/s/Mpc (Planck 2018), about 1.089 × 10⁻⁵² m⁻².

**Verdict rule,** on α_fit of step 5 (central value; the range over the 36 combinations is reported, and if it crosses a boundary both wordings are given):
- 0.1 ≤ α_fit ≤ 10: **the estimate holds**: a coupling of order one gives the observed dark energy.
- 0.01 ≤ α_fit < 0.1 or 10 < α_fit ≤ 100: **strained**.
- otherwise: **the coincidence is lost**: with a coupling of one the mechanism misses the observed value by more than a factor of 100.

The same wording is also reported for step 4, which keeps the letter's normalization.

**Exact statements (Lean, with SymPy rederivation).**
- (a) ∫₋₁¹ |u| du / 2 = 1/2: the normalized spin average.
- (b) 3∫ₓ¹ (1 − u²)² u² du = 8/35 − x³ + (6/5)x⁵ − (3/7)x⁷, so ε = 8/35 without the cut.
- (c) The cut 2m_t(T_end) = T_end is x_end² = 4m_t²/(T_ew² + 4m_t²).
- (d) 32π³ √(45/(4π³g)) = 48 √(5π³/g): the prefactor of eq. 13.
- (e) Mean field: with potential (λ/4)(φ² − v₀²)², v² = v₀²(1 − T²/T₀²) and ideal-gas trace 2DT²v², 2D = λv₀²/T₀², the total trace is λv₀⁴T²/T₀², against λv₀⁴(T²/T₀²)(1 − T²/T₀²) for the gas alone.

**Independent checks.**
1. SymPy: eq. 13 from eqs. 10 to 12; the massless limits π²/12, π²/6, 3ζ(3)/2 and 2ζ(3); eqs. 1 and 3 keep u·u, s·u and s·s constant.
2. Thermal integrals by quadrature and by their Bessel-function and exponential series; agreement 1e-9.
3. Monte Carlo of eq. 2: 10⁶ particles drawn from the equilibrium distribution with isotropic rest-frame spins, each spin boosted to the cosmic frame. The mean loss rate must equal the N = 1 expression within four standard errors at m/T = 0.1, 1 and 3, for both statistics.
4. The integral of step 5 by adaptive quadrature in T and as an ODE in ln a; agreement 1e-6.
5. Where the integral of step 5 comes from: its shares above the letter's cut, between the cut and 125.7 GeV, and below.

**Disclosure of hand work done before registering.**
1. I checked by hand that eq. 13 follows from eqs. 10 to 12, and that the letter's 4αΛ_obs is reproduced only with the cut as printed (ε ≈ 2.2 × 10⁻⁴; I get 3.4 to 3.7).
2. Evaluating eq. 7 as a normalized average I get |s|T/m where the letter's next line has 4π|s|T/m: the measure of the spin sphere appears in the numerator and not in the denominator. I believe eq. 8 is too large by 4π. Check 3 tests this against eq. 2 directly, and step 4 keeps the printed factor.
3. The cut keeps the first 4% of the cooling below T_ew. At T_end the top has m_t = T/2 and is still abundant. By hand, with exact thermal factors, I estimate in units of αΛ_obs: step 1 about 340, step 2 about 3,300, step 3 about 7,000 to 8,000, step 4 about 12,000 to 30,000, step 5 about 1,000 to 2,500, so α_fit between 4 × 10⁻⁴ and 10⁻³. I therefore expect **the coincidence is lost**. The verdict bands were written after these estimates; they are fixed here so that they cannot move afterwards.
4. I looked at the equation-of-state table before registering: Δ lies between 0.70 and 1.2 from 50 to 160 GeV and does not vanish at the crossover, whereas the letter's trace m_t²(T)/2T² vanishes there.

**Scope and limits.** The force law, the equilibrium assumption and Λ₀ = 0 are the letter's and are not tested. "Mass" in eq. 1 is the mass given by the Higgs field, zero above the crossover in the profile used; thermal masses are left out, as in the letter (if they counted, the integrand would grow like T⁶ and the result would depend on the reheating temperature). Particles beyond the standard model are left out. α is free: the test can show what coupling the mechanism needs, and it cannot confirm the mechanism. The only observational input is Λ_obs from Planck 2018; Euclid and DESI data are not used. No tolerance of an earlier unit changes. The project has not solved dark energy.

**Amendment, posted before the first complete run (2026-12-01).** A first run started at 18:28:31 UTC and stopped within one second, before any registered number was computed. The identity script failed on statement (a): I had declared the integration variable positive, so |u| was read as u. The main script stopped at a self-check while it loaded the table (point 1). No value of any step existed or was seen. Both faults are repaired and the method is unchanged. Three points are fixed here before the rerun.

1. **Description of the table corrected.** The table's first gap runs from 109.95 to 125.33 GeV: its first row above the gap is at 125.333 GeV, where I wrote 125.7. The registered split point stays 125.7 GeV, which is the table row at 125.667 GeV. The variant "Δ held" holds Δ at that row's value below it, and the shares of check 5 are split there. The second gap is 269.67 to 292 GeV, as written.
2. **Steps 1 and 2 are the top quark alone,** without the letter's factor 1.07 for the gauge bosons, which enter explicitly in step 3. Step 0 is reported with and without that factor.
3. **Numerical details.** Integrals over T are split at the table's rows and at every 2 GeV, each piece by adaptive quadrature to a relative 1e-10. The thermal integrals use 256 Gauss–Legendre points in w = √(E/T − m/T). Step 0 is also run through the integrator with the letter's approximations as a self-test, and its ratio to the closed form is reported. SymPy adds one identity to check 1: the working formula with the letter's inputs is the integrand of eq. 13.

The steps, the 36 combinations, the verdict bands, the exact statements and the checks stand as registered.
