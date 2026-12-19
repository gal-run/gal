# Protocol of the Causal Entropic Principle test (texts as posted)
Registration and one amendment, posted on pull request 5522, both before any run. The texts below are the posted ones.

---

Registration: private record monorepo#5522 comment 7613880297

## Registration: COSMOS-CAUSAL-ENTROPIC-20261211 (before any script)

**Question.** Is the observed vacuum energy still typical under the Causal Entropic Principle when the principle's own calculation (Bousso, Harnik, Kribs and Perez 2007) is redone with today's measured star formation history and the Planck 2018 value of ρ_Λ?

**Who started it, and why.** I started this unit under the founder's standing directions for this loop ("New-idea screening", "Attack the cancellation"; "continue the research", 2026-12-09). It follows units 13 to 15, which closed the Deser and Woodard model (#5518, #5521, #5522).

A fresh screening on 2026-12-11 ranked this proposal first, with a score of 4 of 10 under unit 12's rubric. The record is screening-20261211.json in the loop state. Second was cosmologically coupled black holes with Gaia BH3 (3 of 10). That claim is already rejected at more than 10σ (arXiv:2506.19589) and k < 0.48 at 95% (GWTC-5.0, arXiv:2612.06749). Third was Nottale's scale-relativity value of Λ (2 of 10): the author gives a set of variants, Ω_Λh² from 0.311 to 0.389, depending on the chosen mass.

**What this unit can and cannot show.** The proposal makes a statistical prediction: a probability distribution for ρ_Λ under three assumptions:
- a landscape with a flat prior near ρ_Λ = 0;
- the causal-diamond measure;
- observations in proportion to entropy production.

This unit tests only whether the observed value is typical under that distribution. It cannot test the landscape, the measure or the observer weighting. No outcome confirms the principle, and no outcome solves dark energy.

**The authors' claim.** In arXiv:hep-th/0702115 (Phys. Rev. D 76, 043513), the probability is dP/d log ρ_Λ ∝ ρ_Λ ΔS(ρ_Λ). Here ΔS is the matter entropy produced inside the causal diamond, and it is dominated by "dust heated by stars".
- **Geometry.** a(t) = t_Λ^{2/3} sinh^{2/3}(3t/2t_Λ), with t_Λ = (3/8πρ_Λ)^{1/2}. The conformal lifetime is Δτ = 2.804 t_Λ^{1/3}. The diamond's comoving radius is r = Δτ/2 − |Δτ/2 + τ|, and V_c = 4πr³/3.
- **Entropy rate.** Each star produces entropy at L/T_eff with L ∝ M^3.5 and lives 10¹⁰ yr (M☉/M)^2.5. Half its light is reprocessed by dust at 20 meV. The IMF is a modified Salpeter IMF: M^−2.35 above 0.5 M☉ and M^−1.5 below, from 0.08 to 100 M☉. The rate is convolved with an observed star formation rate (eqs. 3.14 to 3.22) and integrated over the diamond (eq. 3.24).

Results (Planck units, ħ = G = c = k_B = 1):
- with the Nagamine et al. (2006) star formation rate ("N"), the median is 5.6 × 10⁻¹²³ and the 1σ band runs from 4.2 × 10⁻¹²⁴ to 5.8 × 10⁻¹²²;
- with Hopkins and Beacom (2006) ("H"), the median is 2.1 × 10⁻¹²³ and the band runs from 2.4 × 10⁻¹²⁴ to 1.4 × 10⁻¹²².

The authors conclude that "the observed value is well within the 1σ region, and hence, not unlikely".

**Prior work.** INSPIRE lists 124 records citing hep-th/0702115, and I read all of their titles. I read in full sections 1 to 4 of hep-th/0702115, and the abstracts and conclusions of the papers below.
- **Cline, Frey and Holder** (arXiv:0709.4443) recomputed the distribution for Λ alone with the Hernquist–Springel analytic star formation model and found "good agreement". When Q also varies, the observed Q has about 1/8 of the peak probability.
- **Phillips and Albrecht** (arXiv:0903.1622) find that inhomogeneity can leave the prediction "intact or dramatically altered", depending on the measure and on black-hole evaporation.
- **Bousso and Leichenauer** (arXiv:0907.4917) find the observed values within the central 2σ of nearly all their distributions.

I found no recomputation that uses a star formation history measured after 2014.

**What is computed.** Everything follows the authors' equations unless stated otherwise. The F⋆ rescaling of eq. 3.23, the Press–Schechter dependence of the star formation rate on ρ_Λ, is not modelled; the authors call it "only a tiny correction". ρ_Λ runs over 10⁻¹²⁸ to 10⁻¹¹⁸ on a logarithmic grid. The median and the 1σ band are the 50th, 16th and 84th percentiles in log ρ_Λ.

- **P (precondition): reproduce the published distributions.** Star formation rates and time conversion:
  - **N:** Nagamine et al.'s Fossil model, 0.57·(t/1.5 Gyr)e^(−t/1.5 Gyr)/I₁ + 0.43·(t/4.5 Gyr)e^(−t/4.5 Gyr)/I₂. Each Iᵢ normalises its component to unit integral up to t₀.
  - **H:** Hopkins and Beacom's fit, (0.0170 + 0.13z)h/[1 + (z/3.3)^5.3], with h = 0.7.
  - **Time:** z is converted to t with (Ω_m, Ω_Λ, h) = (0.3, 0.7, 0.7).
  - **Tolerance:** each median must match within a factor 1.5, and each band edge within a factor 2.
- **Item 1 (primary): today's star formation history and ρ_Λ.**
  - **Star formation rate:** Madau and Dickinson (2014, eq. 15), ψ(z) = 0.015(1+z)^2.7/[1 + ((1+z)/2.9)^5.6], converted to t with Planck 2018 (H₀ = 67.36, Ω_m = 0.3153).
  - **Observed value:** Planck 2018 (TT,TE,EE+lowE+lensing), Ω_Λ = 0.6847, which is ρ_Λ = 3Ω_Λ(H₀t_P)²/8π = 1.13 × 10⁻¹²³.
  - **Reported:** the median and 1σ band; the percentile q of the observed ρ_Λ; the time of peak entropy production; and t_Λ divided by that peak time.
- **Item 2 (sensitivity, reported, not judged).** Item 1 is repeated three ways:
  - with Madau and Fragos (2017, eq. 1), ψ = 0.01(1+z)^2.6/[1 + ((1+z)/3.2)^6.2];
  - with a Kroupa IMF, M^−1.3 below 0.5 M☉ and M^−2.3 above;
  - with the published ρ_Λ of the paper, 1.25 × 10⁻¹²³.
- **Verdict.**
  - If P fails: "the published distribution is not reproduced". Item 1 is still reported, with that label.
  - Otherwise, from Item 1:
    - 0.16 ≤ q ≤ 0.84 gives "the observed value is typical under the Causal Entropic Principle (central 68%)";
    - 0.025 ≤ q < 0.16 or 0.84 < q ≤ 0.975 gives "within the central 95%, outside the central 68%";
    - otherwise, "the observed value is atypical under the Causal Entropic Principle".

**Checks.**
- **S (SymPy).**
  - a(t) solves the Friedmann equation for matter plus ρ_Λ.
  - The closed form τ(0) = −Γ(1/3)Γ(1/6)/(3√π)·t_Λ^{1/3} ≈ −2.804 t_Λ^{1/3} (the paper's eq. 3.8 value) matches the conformal-time integral.
  - The diamond's comoving volume peaks at τ(0)/2.
  - With a constant entropy rate, ρ_Λ ΔS does not depend on ρ_Λ (the paper's eq. 4.3).
  - The lifetime inversion of eq. 3.20.
  - Controls that must fail: a t^{1/2} scale factor in the Friedmann check, and Γ(3/4) in place of Γ(1/3) in τ(0).
- **Lean.**
  - The diamond radius min(s, Δ − s) is at most Δ/2.
  - A rate independent of ρ_Λ gives a weight ρ_Λ · (K/ρ_Λ) = K.
  - M_max(Δt) is antitone in Δt.
  - Fresh build, separate kernel replay, and a missing-theorem control.
- **Independent check.** mpmath at 30 digits, importing nothing from the main script or from SciPy. V_c comes from direct quadrature of the conformal-time integral, not the hypergeometric form, using its own quadrature for the stellar convolution and ΔS.
  - Tolerance on ΔS at 9 values of ρ_Λ: 10⁻⁶ relative.
  - Tolerance on the medians, band edges and q: 10⁻³ in log₁₀ ρ_Λ.

**Hand estimates (before any code).** The peak of entropy production lags the star formation peak by about half a gigayear: 3.3 against 2.8 Gyr for H. The preferred ρ_Λ scales roughly as (peak time)⁻². Madau and Dickinson's rate peaks when the universe was about 3.5 Gyr old, so its entropy peak should come near 4 Gyr.

| Quantity | Estimate |
|---|---|
| P, N | median ≈ 5.6 × 10⁻¹²³, band ≈ 4 × 10⁻¹²⁴ to 6 × 10⁻¹²² |
| P, H | median ≈ 2.1 × 10⁻¹²³, band ≈ 2.4 × 10⁻¹²⁴ to 1.4 × 10⁻¹²² |
| Item 1: peak of entropy production | ≈ 4 Gyr |
| Item 1: median | ≈ 1.4 × 10⁻¹²³ (1 to 2 × 10⁻¹²³) |
| Item 1: 1σ band | ≈ 1.6 × 10⁻¹²⁴ to 9 × 10⁻¹²³ |
| Item 1: q for 1.13 × 10⁻¹²³ | ≈ 0.45 |
| Item 2 | Madau and Fragos within 0.1 dex of Item 1; Kroupa IMF within 0.1 dex |

Expected verdict: "the observed value is typical under the Causal Entropic Principle (central 68%)".

**Assumptions stated now.**
- A homogeneous, flat FRW universe with matter and ρ_Λ. The radiation era is neglected, as justified in the authors' Appendix A.
- All other physics is fixed. The star formation rate keeps its form in cosmic time for every ρ_Λ, apart from the unmodelled F⋆.
- A constant effective dust temperature, as in the authors' work.
- Phillips and Albrecht's inhomogeneity, and late-time sources such as black-hole evaporation, are not modelled.
- Only ρ_Λ > 0 is considered.

**Data.** Published numbers only:
- Planck 2018 (A&A 641, A6);
- the four star formation fits named above, taken from their papers (Nagamine et al. 2006, ApJ 653, 881; Hopkins and Beacom 2006, ApJ 651, 142; Madau and Dickinson 2014, ARA&A 52, 415; Madau and Fragos 2017, ApJ 840, 39);
- hep-th/0702115.

No Euclid or DESI data are used.

**Files.**
- `python/causal_entropic.py`
- `python/causal_entropic_identities.py`
- `python/causal_entropic_checks.py`
- `lean/CausalEntropic.lean`
- `scripts/causal_entropic_replay.sh`

Their digests will be posted in an amendment before the run. No reviewer agents will read the scripts. The independent check is the review of the numbers.

---

Amendment 1: private record monorepo#5522 comment 7614662340

## Amendment 1 to COSMOS-CAUSAL-ENTROPIC-20261211 (before any run)

I am posting this before any registered case has been computed. The scripts are at pre-run commit `83cf5ac9090a610e97985f6f321c2bfb8da5d770` on branch `cosmos-causal-entropic-20261211`.

**What ran before this amendment.** All of it was development, and none of it computed N, H, Madau and Dickinson, Madau and Fragos or the Kroupa case:
- The main script's functions were exercised only on two toy star formation rates: a delayed exponential with τ = 3 Gyr, and (12 Gyr − t)·t^1.5 floored at zero, which has a kink. The runs measured speed, warnings, and the agreement between the tabulated rate and direct integration.
- The independent check's functions ran on the same two toys against the main script. Then both scripts' `main()` ran end to end once, with every registered star formation rate replaced by a toy (the two above and a delayed exponential with τ = 2 Gyr), to test the result handling.
- The identities script ran three times on the seat. On the first run S5 failed, because `sympy.solve` also returned the two complex fifth roots; the check now keeps the one positive real root. For the second run, S4 was rewritten to make the change of variables with SymPy's `transform` instead of by hand. The second run gave 8 of 8 as expected, and so did a third after an unused symbol was removed.
- The Lean module was compiled three times:
  1. On the seat it compiled with two linter warnings: the deprecated `push_neg` and an unused hypothesis. Both are removed.
  2. On the seat, clean, with the replay script.
  3. On the worker, clean, as a probe.

The toy runs changed the numerics as follows. Each change was made before any registered case ran:
1. **Two integration variables.** At late times, a log-age variable squeezed the star formation peak into a sliver, which caused round-off. The convolution now integrates ages up to t/2 in log age and older stars in log formation time.
2. **Two-pass tolerance.** A first pass at relative 10⁻⁴ sets each integral's scale. The second pass asks for 10⁻⁹ relative accuracy, or 10⁻¹¹ of that scale.
3. **Earlier start.** The table now starts at 1,000 yr instead of 1 Myr. At ρ_Λ = 10⁻¹¹⁸ the diamond closes after about 14 Myr, so the first millions of years matter there.
4. **Denser, split table.** The table has 16,001 nodes, split at the star formation kink, at DT_BREAK and at DT_END, where the oldest stars cross 0.5 M☉ and die. Where a star formation rate stops (H), the entropy rate falls to zero like (t_end − t)³ at t_end = floor time + DT_END, so that stretch is tabulated as R^(1/3).
5. **Registered percentiles.** The percentiles are the registered 0.16, 0.50 and 0.84. The Gaussian 0.1587 and 0.8413 are not used.

sha256 of the files the run uses:

```
3ecb9b3d3cd8a172558363d7e812aca96108c1f908f5efc68fe3c9ee4497f8aa  python/causal_entropic.py
02b65f4cf55ae8ca67fa8a289f706b21270986909290568402930f69fe3b457b  python/causal_entropic_identities.py
c46648b22d8c70e73c4a818d1e175e7c9965c6e35180597ae8742fa436b13ec6  python/causal_entropic_checks.py
8a91a91f9763abc4141ff9746249d74696dc082f2adb25788bc787f6164820e8  lean/CausalEntropic.lean
1559d48b95e4f2979b95ec4a8fe9d53cd6d710046a78c0cb82188c54994191cd  scripts/causal_entropic_replay.sh
```

**Inputs the registration named without values.**

| Item | Value used |
|---|---|
| Planck time, gigayear, megaparsec | 5.391247 × 10⁻⁴⁴ s; 3.15576 × 10¹⁶ s; 3.0856775814913673 × 10²² m |
| Observed ρ_Λ (Planck 2018) | 3Ω_Λ(H₀t_P)²/8π = 1.1320 × 10⁻¹²³ with H₀ = 67.36, Ω_Λ = 0.6847, Ω_m = 0.3153 |
| Age for the N normalisations | t₀ = 13.467 Gyr, from (Ω_m, Ω_Λ, h) = (0.3, 0.7, 0.7) |
| H for z < 0 | \|z/3.3\|^5.3 in the denominator, and a floor at zero from z = −0.0170/0.13 (t = 15.482 Gyr) |
| Madau–Dickinson, Madau–Fragos and N after today | Continued as written, in 1 + z = 1/a for a > 1; N in its delayed exponentials |
| IMF | ξ(M) = M^−2.35 above 0.5 M☉, continuous below with M^−1.5; constant factors drop out of the normalised distribution: ⟨M⟩, the 3.7 × 10⁵⁴ coefficient, T_eff and the ½ |
| Kroupa (Item 2) | M^−2.3 above 0.5 M☉ and M^−1.3 below, the same 0.08–100 M☉ range and the same lifetimes |
| Time range | 10⁻⁶ to 6,424 Gyr (DT_END + 900 Gyr, DT_END = 5,524 Gyr). For N and the Madau fits, every star formed in the first 900 Gyr has died by 6,424 Gyr, and the later rates are below 10⁻²⁰ of their peaks. H is exactly zero after t_end = 5,539.8 Gyr. |
| Grid in ρ_Λ | log₁₀ρ_Λ from −131 to −115 in steps of 0.025. The verdict uses only the registered −128 to −118, normalised there; the mass outside, on the wider grid, is reported as a diagnostic. |

**What the scripts do where the registration left room.**

1. **Geometry.**
   - The main script uses the incomplete-beta form of the conformal time, J(u) = I · I_{1−e^{−2u}}(⅓, ⅓) with I = 2^{−1/3} B(⅓, ⅓) and u = 3t/2t_Λ.
   - So V_c ∝ t_Λ · min(J, I − J)³, and the diamond's edge is at u = ln 2 / 2, that is t = (ln 2 / 3) t_Λ.
   - A sixth SymPy check (S6) verifies this form: its u-derivative equals −sinh^{−2/3} u, and five values match direct quadrature.
2. **Main computation.**
   - SciPy `quad` with the two passes above.
   - log R on cubic splines in log t.
   - Each weight t_Λ⁻¹ ∫ g(3t/2t_Λ) R(t) dt is split at the diamond's edge, the kink, DT_BREAK and DT_END.
   - The CDF is a trapezoid sum on the 0.025-dex grid, inverted linearly.
   - The peak time of entropy production is the maximum of the R table between 0.3 and 60 Gyr.
   - Reported only, not judged: the tabulated rate against direct integration for Madau–Dickinson and H at the nine values of ρ_Λ below.
3. **Independent check.**
   - **Isolation.** mpmath 1.3.0 at 30 digits. It imports nothing from the main script, SciPy or NumPy.
   - **Geometry by direct quadrature.** The conformal time comes from direct mpmath quadrature of ∫ sinh^{−2/3}, never the beta form. It is held on Chebyshev nodes as J/(3u^{1/3}) up to the edge and as the tail divided by e^{−2u/3} beyond. The edge is found by root-finding.
   - **Re-entered inputs.** The star formation fits are re-entered from the papers, and the kernel is re-derived. The age t₀ and the H floor time come from root-finding on a(t).
   - **Entropy rate.** Fixed 20-point Gauss–Legendre panels (its own nodes), split at a third of the age, not a half. It is held as log R, or R^{1/3}, on 16-node Chebyshev panels of width at most 0.5 in log t.
   - **Weights.** Gauss–Legendre panels of width 0.25 in log t.
   - **Distribution.** Twenty 0.5-dex panels of 10 Gauss–Legendre nodes over −128 to −118. Percentiles by bisection.
   - **Comparisons, for all five cases.**
     - ρ_Λ ΔS at log₁₀ρ_Λ = −126, −125, …, −118: relative 10⁻⁶, as registered.
     - Medians and band edges: 10⁻³ in log₁₀ρ_Λ, as registered.
     - q: the registered 10⁻³ in log₁₀ρ_Λ is applied as follows. The log₁₀ρ_Λ at which the check's CDF reaches the main script's q must lie within 10⁻³ of log₁₀ of the observed value.
     - Added:
       - the geometry constants and t₀ (relative 10⁻¹²–10⁻¹³);
       - the peak time (relative 10⁻⁴);
       - the P flags, the Item 1 label and the verdict, recomputed from the check's own numbers.
   - **Self-checks** (must pass):
     - the Chebyshev geometry against direct quadrature at six values of u (10⁻²⁰);
     - the closed-form kernel against quadrature at five ages for both IMFs (10⁻²⁰);
     - the rate table against direct evaluation at five times per case (10⁻⁷; the kinked toy reached 1.3 × 10⁻⁹).
4. **Lean.**
   - `radius_le_half` and `flat_weight` are as registered.
   - `mmax_antitone` states M_max(Δt) = (10/max(Δt, 10⁻⁴))^{2/5}, with Δt in Gyr, through fifth powers: M_max⁵ = (10/max(Δt, 10⁻⁴))². This keeps the module within the `Mathlib.Tactic` imports the worker has built.
   - Added: `cap_continuous`, 100⁵ = (10/10⁻⁴)², the cap of 100 M☉ joining the power law at 10⁵ yr.
   - The replay audit is unit 15's: fresh build, separate kernel replay, missing-theorem control.

**Where it runs.** The SSM relay of the earlier units has been retired (#5566). The run goes to the same research worker, over an internal route. It runs as an unprivileged user, at nice 12, in the cold tree `/var/tmp/imagined-cosmos-resume-20261201`, with that tree's Python 3.12.3, NumPy 2.5.5, SciPy 1.18.1, SymPy 1.14.0, mpmath 1.3.0, and Lean 4.36.0 with Mathlib. Each script runs once, and nothing is rerun or changed after the run starts.

No outcome confirms the Causal Entropic Principle or the landscape, and none solves dark energy.
