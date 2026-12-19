# Protocol: does a variation of the Planck mass give Ω_Λ = 0.704?

The registration and its two amendments, as posted on pull request 5388 of gal-run/monorepo, each before the work it concerns. None was edited after posting. Result: [PLANCK-MASS-VARIATION.md](PLANCK-MASS-VARIATION.md).

| Post | Posted (UTC, 2026-12-01) | Before |
| --- | --- | --- |
| Registration (private record monorepo#5388 comment 7322681314) | 19:21:34 | any code, proof build or run |
| Amendment 1 (private record monorepo#5388 comment 7323591423) | 19:52:14 | the first run of any numerical or symbolic script (19:52:59) |
| Amendment 2 (private record monorepo#5388 comment 7323666976) | 19:54:40 | the second run (19:54:42) |

## Registration, posted 19:21:34 UTC

*Registration: does a variation of the Planck mass give Ω_Λ = 0.704?*

Posted before any code, build or run for this unit. Started by the agent under the founder's standing directions of 2026-12-01 ("New-idea screening", "Attack the cancellation"); research files only, existing worker, no Euclid or DESI data.

**The claim under test.** Lombriser (arXiv:1901.08588, Phys. Lett. B 797, 134804, 2019) varies the Einstein–Hilbert action S = (M²/2)∫√−g (R − 2Λ) + ∫√−g L_m also with respect to the Planck mass squared M². This gives the constraint ∫√−g (R − 2Λ) = 0 (the letter's eq. 3) and, with the trace of the field equations G_μν + Λ g_μν = T_μν/M² (eq. 2), M²Λ = ⟨T⟩/2 (eq. 4), where ⟨·⟩ is the average over space-time. Evaluated on matter cells that end as bound structures, with ⟨τ⟩ = ρ̄_m0 ∫dln a H⁻¹ / ∫dln a H⁻¹ a³y³ (eq. 12), the letter finds ⟨τ⟩/(M²Λ_obs) → 2 for critical cells (eq. 15) and, for a uniform prior on the relative cell radius y with y = 1/2 today, Ω_Λ = 0.704 (eq. 16). The precursor (arXiv:1805.05918, JCAP 2018) uses Kaloper and Padilla's rule Λ = ⟨T⟩/(4M²) and finds 0.697. Two later papers (arXiv:2003.04303, arXiv:2012.01838) repeat 0.704. It is a published value of the present dark-energy fraction with no fitted number, and this project has not examined it.

**Why I doubt it, stated before the test.** For pressureless matter the trace in eq. 4 is T = −ρ in the convention of eq. 2, so eq. 4 gives a negative Λ. Eq. 12 puts ⟨τ⟩ = +⟨ρ_m⟩. This is the sign found for Kaloper and Padilla's rule in this project's unit of this morning (SEQUESTER-LEFTOVER.md) and by Avelino (arXiv:1410.4555). I may be missing a convention; the test below is built to find one if it exists.

**Statements to be proved (Lean 4 with Mathlib, rederived in SymPy without reading the Lean file).**

* (a) For a homogeneous universe with dust, radiation, spatial curvature k and Λ, with the Friedmann equations of eq. 2: R − 2Λ = 2Λ + ρ_m/M².
* (b) Hence, on any region of finite four-volume V with ∫ρ_m > 0, eq. 3 forces Λ = −⟨ρ_m⟩/(2M²) < 0; no Λ ≥ 0 satisfies it.
* (c) d(a²ȧ)/dt = 3C/2 + C_r/a − 2ka + Λa³, with C = ρ_m a³/(3M²) and C_r = ρ_r a⁴/(3M²).
* (d) For a universe that begins and ends at a = 0, eq. 3 holds exactly when C_r ∫dt/a = 2k ∫a dt. For dust alone: exactly when k = 0.
* (e) Flat, dust, Λ < 0: a³ ∝ sin²(ωt) with ω² = 3|Λ|/4 solves the Friedmann equation, ⟨ρ_m⟩ is twice the density at the turning point, and eq. 3 holds for every Λ < 0.
* (f) The critical cell: with units in which the cell obeys ḃ² = 1/b − κ + b², the static radius has b³ = 1/2, where the cell's density is 2M²Λ. There the letter's rule gives ⟨τ⟩/(2M²) = Λ and the rule of (b) gives −Λ.
* (g) For every collapsing cell ⟨ρ⟩/(M²Λ) > 2 (the letter's eq. 15).
* (h) For the homogeneous background a³ ∝ sinh²x: ⟨ρ̄_m⟩/(2M²Λ) up to x equals 2x/(sinh 2x − 2x); it is 1 exactly when sinh 2x = 4x, and the precursor's rule gives 1 exactly when sinh 2x = 3x.
* (i) The letter's eq. 8 for general α: total Λ = [(1 − α)Λ + ⟨τ⟩/(2M²)]/(2 − α).

Convention check (SymPy): the Ricci scalar of the Friedmann metric is computed from the metric in all four combinations of signature and Ricci-sign convention. In each I compute R for an expanding dust universe and for de Sitter space, and the constant Λ_c for which de Sitter space solves the vacuum equation of the Lagrangian R − 2Λ_c. If R for dust and R for de Sitter space have the same sign in every convention, then dust and a positive physical cosmological constant enter R − 2Λ_c with the same sign in every convention, and the content of (a) and (b) does not depend on convention.

**Numbers to be reproduced with the letter's own sign, T → +ρ_m** (flat, dust and Λ only, as in the letter):

1. Homogeneous background, Ω_m = 0.315 (Planck 2018; also 0.3111 and 0.3153): immediate collapse today gives 81% of Λ_obs; 100% for collapse at a = 0.926, age 0.88/H₀. Precursor's rule with Ω_m = 0.308 (also 0.3089): 40%, a = 0.712, age 0.65/H₀. Tolerances: ±1 percentage point, ±0.002 in a, ±0.005 in age.
2. Cells: ḃ² = 1/b − κ + b² in units √(Λ/3) = 1 with the background a³ = sinh²(3t/2) and y = b/a. For κ − κ_crit = 10⁻², 10⁻⁴, …, 10⁻¹² the ratio ⟨ρ⟩/(M²Λ) exceeds 2 and (ratio − 2) × t_turn tends to a constant.
3. Ω_Λ at y = 1/2 on the critical cell: 0.704 ± 0.002. Precursor: the cell with ⟨ρ⟩/(4M²Λ) = 1 and y = 1/2 today: 0.697 ± 0.002 and t_max/t₀ = 4 ± 0.05.

**What the action gives instead.** With the sign of (b): the leftover on the critical cell (it should be −Λ_obs), and the classification (d), (e) evaluated numerically for one flat and one closed example.

**How sharp the prediction is, granting the letter's sign.** Under the uniform prior on y the letter's 0.704 is the value at the prior mean. I compute the distribution of Ω_Λ that the prior implies on the critical cell: its 2.5%, 16%, 50%, 84% and 97.5% points, its mean, and the prior probability of landing within 3σ of the Planck 2018 value 0.6847 ± 0.0073. This describes the claim; it is not part of the verdict.

**Independent checks.** (1) The constraint integral computed from the metric form of R along numerically integrated solutions of the second-order equation, with the second derivative taken from the integrated solution and not from the equation, against the trace form 2Λ + ρ_m/M² (tolerance 10⁻⁶ of ∫√−g ρ_m/M²): flat background with Λ > 0 up to today; flat dust with Λ < 0 over a full cycle, where the integral must vanish; one closed dust universe with Λ < 0, where it must equal the value (d) implies; one near-critical cell. (2) The letter's own equation for y (eq. 11) integrated from a_i = 10⁻³ with growing-mode initial conditions, the critical overdensity found by bisection, against the quadrature route of item 3 (tolerance 5 × 10⁻⁴ in Ω_Λ). (3) The near-critical ratio at higher precision with mpmath, κ − κ_crit down to 10⁻⁶⁰.

**Verdict rule.**

* **"the prediction follows from its action"** if (a) or (b) fails, that is, if eq. 3 gives a positive Λ for dust.
* **"the prediction does not follow from its action"** if (a) and (b) are proved, the convention check finds no convention that reverses the sign, and items 1 and 3 reproduce the letter's numbers within tolerance with T → +ρ_m.
* **"sign shown, numbers not reproduced"** if (a) and (b) hold and an item of 1 or 3 is outside tolerance; the result then says which.

If the prediction follows, 0.704 is compared with Planck 2018, 0.6847 ± 0.0073 (TT,TE,EE+lowE+lensing). The verdict concerns the action of the letter's eq. 1 and the precursor's rule. The local theory of the follow-up papers contains a further constant from a three-form flux; I report what its equations say about the size of Λ and do not test it.

**Disclosed before the test.** By hand I have: derived (a), (b), (c), (d) and (e); checked that an Einstein-static cell has R = 6Λ, not 2Λ; reproduced item 1 with the plus sign (81.6%, a = 0.927, age 0.877/H₀; precursor 39.6 to 40.8%, a = 0.713, age 0.650/H₀) and found the conditions sinh 2x = 4x and 3x; estimated item 3 by a hand Simpson sum at 0.70 to 0.71; estimated the 68% range of the distribution at roughly 0.15 to 0.99. Expected verdict: "the prediction does not follow from its action". No script has been written or run.

**Prior work.** INSPIRE lists 122 papers citing the letter and 12 citing the precursor (2026-12-01). I read all titles, searched the text of the two follow-ups and of a 2022 review (arXiv:2210.06810) for the sign of the trace and for the number, looked at how two citing papers (arXiv:1903.02829, arXiv:1903.04825) refer to the precursor, and ran two web searches for comments. I found no test of the sign and no independent recomputation of 0.704. One may exist where I did not look. Avelino (arXiv:1410.4555) and this project's SEQUESTER-LEFTOVER.md give the dust leftover for Kaloper and Padilla's rule; neither refers to the letter.

**Data and scope.** No observational data enter the verdict. Planck values of Ω_m are used only to reproduce the papers' side numbers, and the Planck 2018 Ω_Λ only for the description of sharpness. No Euclid or DESI data. This unit cannot predict the acceleration scale; it tests whether one published prediction of it stands. The project has not solved dark energy.

## Amendment 1, posted 19:52:14 UTC

*Amendment 1 to the registration "does a variation of the Planck mass give Ω_Λ = 0.704?"*

Posted before the first run of any numerical or symbolic script. The Lean module has been written and built once on the worker (it compiles); nothing else has been run. The verdict rule and all tolerances of the registration (private record monorepo#5388 comment 7322681314) stand.

**1. Which Ω_m is judged in item 1.** The letter does not say which Ω_m its side numbers use, and the registration did not say whether the two "also" values are judged. Item 1 is judged at Ω_m = 0.315 for the letter and 0.308 for the precursor; the other values (0.3111, 0.3153; 0.3089) are reported as sensitivity. Disclosed: by hand, after the registration, Ω_m = 0.3111 gives a = 0.922 for the letter's collapse epoch, outside ±0.002 of 0.926, with 80.3% and age 0.875 inside their tolerances; Ω_m = 0.315 gives 0.927. This choice makes the item easier to pass. The letter's three numbers together correspond to Ω_m near 0.314.

**2. Critical cell in closed form.** Derived by hand after the registration: on the critical cell, with z the radius over the static radius, t(z) = (2/√3) artanh √(3z/(z+2)) − 2 arsinh √(z/2) in units √(Λ/3) = 1, and Ω_Λ = tanh²(3t/2) for the background. The main script uses this form and checks it against quadrature; SymPy checks its derivative. By hand z = 0.841 gives t = 0.8105 against 0.8119 needed, consistent with 0.704 within the registered tolerance.

**3. Item 2, the limit.** (ratio − 2) × t_turn tends to 4c with c = ∫(1/2 − b³) dt along the critical cell, by hand about 1.65. The approach is slow, like 1/t_turn, so the table also reports 4 × (t_turn/2 − ∫b³ dt), which tends to the same constant faster.

**4. Precursor's number.** By hand: if t₀ = t_turn/2 and Ω_Λ = 0.697, the cell has κ − κ_crit near 0.011 and mean density near 4.1 M²Λ. I expect the registered item to pass.

**5. Check 1, method.** The second-order equation a″ = −C/(2a²) + Λa/3 is integrated from a = 10⁻⁴ (DOP853, relative tolerance 10⁻¹²). With u = a^(3/2), the metric form is a³R = 4uu″ + (4/3)u′² + 6k u^(2/3); u″ is the finite difference of u′ along the integrated solution on 400,001 equal time steps. A second evaluation with the u″ term integrated by parts is reported next to it. The two stretches with a < 10⁻⁴ are added from the leading series (3C t each). Cases: flat background with Λ = 3 up to Ω_Λ = 0.685; flat dust with Λ = −3; closed dust with k = 1, Λ = −3; a cell with κ − κ_crit = 10⁻³, Λ = 3. Tolerance as registered.

**6. Check 2, method.** Eq. 11 in ln a with y = 1 − δ_i/3, y′ = −δ_i/3 at a_i = 10⁻³; a cell counts as collapsing when it turns (y′ + y = 0) before ln a = 30; bisection to machine precision. Added, not in the registration: the precursor's number by the same route (the δ_i whose mean density is 4 M²Λ), reported without a tolerance.

**7. Check 3, method and tolerance.** mpmath at 120 digits, from the polynomial 1 − κb + b³ itself with b = b_t − s². κ − κ_crit = 10⁻², …, 10⁻¹², then 10⁻²⁰, …, 10⁻⁶⁰. Passes if (ratio − 2) agrees with the main run to a relative 10⁻⁸ for the six common values, every ratio exceeds 2, and the limit constant agrees to 10⁻¹⁰.

**8. What the action gives, examples.** Flat dust with Λ = −0.3, −3, −30; closed dust with k = 1, Λ = −3; added: open dust with k = −1, Λ = −3.

**9. Sharpness.** The q-quantile of Ω_Λ sits at y = 1 − q, because Ω_Λ falls as y rises. The mean is a Gauss–Legendre sum over y with 64 and 128 nodes. Also reported, without a role in the verdict: the probability within 1σ and 2σ of the Planck value and the probability below it.

**10. Lean statements added to the registered list.** The trace form for any perfect fluid, R − 2Λ = 2Λ + (ρ − 3p)/M², and for any geometry from the trace of eq. 2. For (d), Lean proves the identity on any interval where the solution is regular, ∫(2Λa³ + 3C + 2C_r/a − 4ka) dt = 2[a²a′], and the two equivalences; that the boundary term vanishes where a = 0 is shown in SymPy from (a²a′)² = Ca³ + C_r a² − ka⁴ + Λa⁶/3.

**11. Convention check, content.** For each of the four conventions SymPy also computes the trace of T for a dust universe from eq. 2 and checks that it and the Λ_c of de Sitter space have opposite signs: where dust has T = +ρ, a positive Λ_c is anti-de Sitter.

**12. The local theory.** For the remark registered under the verdict rule I use eqs. 3.17 and 3.18 of arXiv:2003.04303: with the three-form flux C the constraint becomes Λ = ⟨T⟩/(2M²) − C̃. Reported, not tested.

## Amendment 2, posted 19:54:40 UTC

*Amendment 2: the first run stopped in check 3; one line of that check changes*

Posted before the second run.

**What ran.** First run on the worker, 19:52:59 to 19:53:08 UTC. The main script and the 68 SymPy identities completed. Checks 1 and 2 completed and passed. Check 3 (mpmath) stopped with a division by zero. The Lean replay, started separately, passed (29 theorems, standard axioms only).

**Cause.** Check 3 evaluated dt = 2s √(b/(1 − κb + b³)) with b = b_t − s². The quadrature rule samples so close to the turn that b_t − s² rounds to b_t, where the polynomial is zero.

**Change.** The polynomial is expanded exactly about the turn: 1 − κb + b³ = s² [(κ − 3b_t²) + 3b_t s² − s⁴], so dt = 2 √(b/((κ − 3b_t²) + 3b_t s² − s⁴)) ds. It is the same integrand without the 0/0. Tolerances, values of κ, precision and everything else in checks 1 to 3 are unchanged. The main script and the identities script are unchanged; the whole run is repeated so that one log covers all three scripts. The log of the first run is kept with the results.

**Seen before this amendment.** All numbers of the main run and of checks 1 and 2:

* item 1, letter (Ω_m = 0.315): 81.60%, a = 0.9273, age 0.8769/H₀; precursor (0.308): 39.63%, a = 0.7133, age 0.6500/H₀;
* item 2: ratios 3.9556, 2.7789, 2.4799, 2.3467, 2.2714, 2.2229 for κ − κ_crit = 10⁻² to 10⁻¹²; limit constant 1.660372;
* item 3: letter 0.704387; precursor 0.697470 with t_max/t₀ = 4.0075;
* sharpness: quantiles 0.0003, 0.0596, 0.7044, 0.9914, 1.0000; mean 0.5890; probability within 3σ of the Planck value 0.0241;
* check 1: metric and trace forms agree to 7 × 10⁻⁹ of the matter integral in all four cases; flat dust with Λ < 0 gives zero; closed dust gives 0.66683, equal to 4k∫a dt;
* check 2: 0.7043865101181 against 0.7043865101184; precursor 0.6974700807606 against 0.6974700807619.

Check 3 has produced no number yet.
