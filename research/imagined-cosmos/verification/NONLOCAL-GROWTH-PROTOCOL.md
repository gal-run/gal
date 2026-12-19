# Protocol of the nonlocal-growth test (texts as posted)
Registration and two amendments, posted on pull request 5405. The registration and Amendment 1 precede the first run; Amendment 2 follows it and precedes the diagnostics it defines. The texts below are the posted ones.

---

Registration: private record monorepo#5405 comment 7432303455

## Registration: COSMOS-NONLOCAL-GROWTH-20261205

Registered before any script of this unit exists or runs. Research-only; no reserved data [GATE: founder data freeze: Euclid and DESI held-out data are reserved]. This does not claim that dark energy is solved; survivors stay 0 unless the registered rule below says otherwise.

### What is tested

Deser and Woodard's 2019 nonlocal model ([arXiv:1902.08075](https://arxiv.org/abs/1902.08075)): gravity with `R[1 + f(Y)]`, `X = box^-1 R`, `Y = box^-1 (dX)^2`, no cosmological constant, and `f` chosen so that the expansion history equals LambdaCDM. The authors state that with `f` fixed "the model is complete" and that "tests of the model must come from its predictions for cosmological perturbations and the growth of structures". Its distances equal LambdaCDM's, so growth is the observable that can distinguish it.

Three claims are tested, in this order:

- **S**: which sub-horizon growth equation follows from the action. Ding and Deng ([arXiv:1908.11223](https://arxiv.org/abs/1908.11223), eqs. 2.35 to 2.38) print `Psi = -(4 pi G a^2 rho delta / k^2) (F + 8V) / [F (F + 6V)]` with `F = 1 + U + f`; Jackson and Bufalo ([arXiv:2303.17552](https://arxiv.org/abs/2303.17552), eqs. 3.23, 3.26, 3.35, 4.2) print `F + 2V` in that denominator, say the `6V` of Ding and Deng should be `2V`, and are not consistent among their own equations (numerator `4V`, `6V`, `8V`, `-8V`).
- **R**: whether requiring the LambdaCDM history fixes `f`, and with it the growth prediction, uniquely.
- **Q**: whether the resulting growth is regular and allowed by the SDSS/BOSS/eBOSS DR16 measurements with the amplitude tied to Planck at early times.

### Prior work read

- Ding and Deng 2019: growth with sigma8 normalised today to 0.811, no chi-square, a pole of the growth equation at `N = -0.328` (`z = 0.39`), "not ruled out"; they also give `|Gdot/G| = 0.717 H0` for the unscreened effective Newton constant and write that the model "seems to be ruled out by Lunar Laser Ranging", then argue a possible screening.
- Jackson and Bufalo 2023: growth "finite within 0< z<2", "a slight difference" from LambdaCDM, sigma8 normalised today, no chi-square, no parameter values.
- Three published fits of the same function disagree: `exp[1.1(Y - 16.7)]` (Deser and Woodard), `exp[2.153(Y - 16.97)]` (Ding and Deng, who attribute the difference to "the small difference of the initial conditions"), `exp[0.73(Y + 16.13)]` (Jackson and Bufalo, as printed).
- Park ([arXiv:1711.08759](https://arxiv.org/abs/1711.08759)) for the original model: the localized and nonlocal formulations differ through homogeneous solutions. Tian and Zhu ([arXiv:1903.11428](https://arxiv.org/abs/1903.11428)) and Belgacem et al. ([arXiv:1812.11181](https://arxiv.org/abs/1812.11181)): `|Gdot/G| ~ H0` in models of this type.
- INSPIRE lists 66 records citing arXiv:1902.08075 (titles and abstracts scanned 2026-12-05). I found no paper that gives a chi-square against DR16 with early-time normalisation, none that quantifies the dependence of `f` on the initial value surface, and no symbolic settlement of the `2V`/`6V` disagreement. A full-text search was not done.

What this unit adds if it runs as registered: a machine-checked statement of the coefficient, a quantified answer to the uniqueness question, and the first chi-square with early-time normalisation.

### Equations (time variable `N = ln a`, prime = d/dN, `xi = h'/h`, `h^2 = Or a^-4 + Om a^-3 + OL`)

Background, from eqs. 4 to 7 and 8 of arXiv:1902.08075 (equal to eqs. 3.2 to 3.9 of arXiv:1908.11223):

- `X'' + (3 + xi) X' = -6 (2 + xi)`
- `Y'' + (3 + xi) Y' = X'^2`
- `F'' + (5 + xi) F' + (6 + 2 xi) F = -6 OL / h^2` for `F - 1 = U + f` (written below for `Fb = U + f`)
- `U' = -2 X' V`, hence `f_Y = (Fb' + 2 X' V) / Y'`
- `V'' + (3 + xi) V' + 12 (2 + xi) (X'/Y') V = -6 (2 + xi) Fb' / Y'`
- constraint (time-time equation): `3 (Fb' + Fb) + (Y' V' - X'^2 V)/2 + 3 OL / h^2 = 0`. The converted text of eq. 27 of arXiv:1902.08075 has `X'^2` without the factor `V`; item S decides which form follows from the action.

Deep in the radiation era, with `y = (Om/Or) a` and `K = OL Or^3 / Om^4`: `X' -> -(3/2) y`, `Y' -> (3/4) y^2`, `Fb' -> -(4/5) K y^4`, and the `V` equation has the solutions `y^3` and `y^-4` plus the particular solution `(16/35) K y^3 ln y`. So `V -> (16/35) K y^3 ln(y / y*)` with a constant `y*` that the equation does not fix. Deser and Woodard's eq. 44 has `y* = 1` (matter-radiation equality); the constraint removes the `y^-4` solution but not `y*`.

Growth (sub-horizon, quasi-static): `delta'' + (2 + xi) delta' = (3/2) (Om a^-3 / h^2) mu delta`, `mu = (F + 8V) / [F (F + cV)]`, `c` from item S.

### Items

**S (symbolic, SymPy 1.14.0; algebra also in Lean 4).**
1. Perturb eq. 8 and eqs. 4 to 7 of arXiv:1902.08075 to first order about the flat FLRW background in Newtonian gauge with one Fourier mode, signature (-+++), symmetrisation with weight 1/2, `f(Y)` expanded to second derivative. Extract the terms of order `k^2`.
2. Report the background time-time and space-space equations (with or without `V` on `X'^2`).
3. Report `delta X`, `delta Y`, `delta V`, `delta U` and the two metric equations at order `k^2`, and solve for `Psi`. Registered candidates for `c`: 2 and 6. Any other result, or a numerator different from `F + 8V`, gives the verdict "growth equation not established" and items Q are not run.
4. Lean: from `F Phi - dU/2 = S`, `F (Phi - Psi) = dU`, `dU = 4V (Psi - 2 Phi)` prove `Psi F (F + 6V) = S (F + 8V)` and `(Psi - Phi)(F + 6V) = 2V (Psi + Phi)`; with the opposite sign of `dU` prove `Psi F (F - 6V) = S (F - 8V)`; prove that for `F + 6V = 0`, `F + 8V != 0`, `S != 0` no solution exists.

My own hand derivation before registering gives `dX = -2(Psi - 2 Phi)`, `dY = 0`, `dV = f_Y dX`, `dU = -2V dX` and therefore `c = 6`, agreeing with Ding and Deng. Recorded as a pre-estimate.

**R (uniqueness).** Planck 2018 TT,TE,EE+lowE inputs from Table 2 of [arXiv:1807.06209](https://arxiv.org/abs/1807.06209): `Om = 0.3166 +- 0.0084`, `H0 = 67.27`, `sigma8 = 0.8120`, `r_drag = 147.05 Mpc`; `Or h^2 = 4.184e-5` (T = 2.7255 K, N_eff = 3.046); `OL = 1 - Om - Or`. The system is integrated in scaled variables (`X'/y`, `Y'/y^2`, `Fb/(K y^4)`, `V/(K y^3)`, ...) from `N = -45` with the radiation-era values above, relative tolerance 1e-11.

Branches of `V`:
- **A** (the authors'): `V = (16/35) K y^3 ln y` at `N = -45`, with `V'` from the constraint. Control: eq. 44 of arXiv:1902.08075 with all printed terms imposed at `N_DW = 14` (`N = -14`) must give the same `V(0)` to 1e-6 relative; if not, branch A is defined by eq. 44 and the difference is reported.
- **Z(N_i)** (retarded from a finite surface, as Ding and Deng): `V = V' = 0` at `N_i` in {-12, -16, -20, -30, -45}.

Outputs per branch: `V`, `F`, `F + 6V`, `f`, `Y` today; slope and offset of a least-squares line of `ln f` against `Y` over `z <= 1`, `z <= 5`, `z <= 20` (200 points equally spaced in `N`, where `f > 0`); the residual of the constraint, relative to the largest of its three terms, at `z` = 1000, 100, 10, 1, 0.

Decision for R: if `V(0)` differs between A, Z(-16) and Z(-30) by more than 1 percent of `|V_A(0)|`, the result is "the LambdaCDM requirement does not fix f: a one-parameter family remains, set by the initial value surface". Then `dV(0)/dN_i` is reported with the linearity of `V(0)` in `N_i`. Otherwise "unique".

Pre-estimate: not unique, with `V(0)` linear in `N_i` and no finite limit as the surface moves to the infinite past. I have no hand estimate of today's values.

**P (reproduction; reported, not a gate).**
- P1: at Deser and Woodard's inputs (`Om/Or = 3403`, `Om = 0.3153`), branch A: does any of the three windows give slope within 0.1 of 1.1 and offset within 0.2 of 16.7?
- P2: at Ding and Deng's inputs (`Om = 0.315`, `Or = 9.265e-5`), branch Z(-16): slope within 0.1 of 2.153 and offset within 0.2 of 16.97 in any window?
- P3: same branch: a zero of `F + 6V` at `N = -0.328 +- 0.01`; and `|F'/F| = 0.717 +- 0.02` today.

**Q1 (controlled dynamics).** Per branch on the Planck inputs, and for branch A at `Om` -+ 2 sigma (0.2998, 0.3334): zeros of `F` and of `F + cV` for `0 <= z <= 99`. A zero of `F + cV` at `z_p` means the quasi-static growth equation has a pole there: "linear growth singular at z_p in the quasi-static approximation; no prediction below z_p". The unit does not solve the full perturbation equations.

**Q2 (growth).** `delta` integrated from `z_i = 99` with `delta = a`, `delta' = delta`, for the model and for LambdaCDM with the same start; `sigma8(z) = 0.8120 delta(z) / delta_LCDM(0)`, so both share the early amplitude. Controls: `z_i = 49` and `z_i = 9`. `|F - 1|` and `|V|` at `z_i` are reported. Predictions only for bins with `z > z_p + 0.02`.

Data: the public SDSS DR16 "BAO-plus" Gaussian likelihoods (release `DR16cosmo/tags/v1_0_1`), downloaded 2026-12-05, sha256 of the data vectors: BOSS DR12 z = 0.38, 0.51 `682af33e...`, covariance `9d7d7a73...`; eBOSS LRG z = 0.698 `81c29b1b...`, `c33caf5a...`; eBOSS QSO z = 1.48 `197608b1...`, `19d6ccae...`; MGS z = 0.15 `a9dc9641...`, `fd1754bf...`. Each block is used with its full covariance; distances (`D_M/r_d`, `D_H/r_d`, `D_V/r_d`) are computed from the Planck inputs and are the same for both models. A growth bin without a prediction is removed with its row and column. The ELG sample (non-Gaussian grid) is outside the primary set; variant: add `0.315 +- 0.095` at z = 0.85 from Table 3 of [arXiv:2007.08991](https://arxiv.org/abs/2007.08991). Second variant: growth values alone with their marginal errors.

`Dchi2 = chi2_model - chi2_LCDM` on identical bins, for branch A at the three `Om` values and the three `z_i`:
- `Dchi2 >= 25` in all nine: "excluded by DR16 growth"
- `9 <= Dchi2 < 25` in all nine (or a mix of this and the line above): "disfavoured"
- `Dchi2 <= -4` in all nine: "preferred over a constant"; this alone validates nothing, and a registered CMB-lensing unit would follow
- anything else: "not distinguished from a constant"

**L (description only).** Unscreened `Gdot/G = -F'/F H0` today against lunar laser ranging, `(-5.0 +- 9.6)e-15 / yr` ([Biskupek, Mueller and Torre 2021](https://arxiv.org/abs/2012.12032)); `(7.1 +- 7.6)e-14 / yr` (Hofmann and Mueller 2018) as the older value. This quantity does not depend on the branch. The authors' screening argument (the sign of `Y` in bound systems) is assumed by them and is not tested here.

### Verdict rule

1. S fails: "growth equation not established".
2. Otherwise the verdict has three parts, each from its rule above: uniqueness (R); dynamics on branch A (Q1); growth on branch A (Q2). If R says "not unique", Q1 and Q2 are also reported for every Z branch, and the summary line is "no unique growth prediction".
3. "Validated alternative" is not available from this unit under any outcome: `f` encodes the measured dark-energy fraction, so the acceleration scale is an input, and a preference in Q2 would still need independent observations.

### Independent check

A second script, sharing no code: mpmath at 30 digits, `X'`, `Y'`, `Fb` from their retarded integrals (eqs. 25, 26, 30 of arXiv:1902.08075) by quadrature instead of differential equations, `V` and `delta` by its own Taylor-series integrator in `ln y`. Required agreement with the main run: 1e-6 relative in `V(0)`, `F(0)`, `z_p`, and 1e-6 absolute in each `f sigma8`, for branch A and Z(-16) on the Planck inputs.

### What would change my mind

- `c = 2`: Jackson and Bufalo are right, Ding and Deng's pole is an error, and Q runs with `c = 2`.
- R "unique": the three published fits differ for another reason, which the unit would then have to find before any growth verdict.
- A method change after this point is posted here as an amendment before the run it concerns.

---

Amendment 1: private record monorepo#5405 comment 7432525694

## Amendment 1 to COSMOS-NONLOCAL-GROWTH-20261205 (before the first run)

Posted before any script of this unit has run. Pre-run commit with the scripts as first written: `afbcefe7eb45262382591fde9fc328be97ea4c11`. Three independent reviewers read the scripts against the registration and the papers without running them; all three rederived the scaled background system by hand and found it correct, and one confirmed analytically that the `V` equation leaves the constant `y*` free. Their findings lead to these changes and clarifications. No tolerance, threshold or verdict wording of the registration changes.

**Clarifications of what the scripts do**

1. Branch A, `V'` at the start: taken as the derivative of the radiation-era solution, `V'/(K y^3) = 16/35 + 3 V/(K y^3)`, which is the content of the constraint at its first non-trivial order. Solving the constraint with leading-order background values at `N = -45` would be ill-conditioned and would select a different constant.
2. The Z branches start `V` and `U` from zero at `N_i` while `X`, `Y` and `U + f` are the solutions retarded from the infinite past (a start with all fields zero at `N_i` cannot reproduce LambdaCDM there). They violate the time-time constraint at the surface by a term that decays as `a^-6`; the registered constraint residuals show this.
3. Spread for item R: `(max - min)` of `V(0)` over A, Z(-16), Z(-30), divided by `|V_A(0)|`.
4. If the control (eq. 44 at `N = -14`) disagrees with the radiation-era start by more than 1e-6, branch A is eq. 44 everywhere, as registered, including the matter-density cases and item P1.
5. A zero of `F` is treated like a zero of `F + cV`: both are poles of the growth equation; the result lists them separately.
6. A pole at or above the start of a growth integration gives "no growth prediction" for that case; the run continues.
7. If R comes out "unique", no growth verdict is given in the summary (the registration requires the difference between the published fits to be explained first); the growth numbers are still reported.
8. Variant "growth values alone": the growth rows and columns of each covariance are kept, including the correlation between the two BOSS bins.
9. Distances in the matter-density cases use that case's matter density; `H0`, `sigma8` and `r_drag` stay at the central values. Both models share the distances in every case.
10. Item S: the symbolic script requires SymPy 1.14.0, writes the solved perturbations and the order-`k^2` equations as text, and marks the comparisons with forms that are not expected to hold (the equations without the factor `V`, and the two candidate coefficients) as outcomes, not as required identities. "Established" requires one of the two candidate coefficients, the factor `V` in both background equations, and every other identity.
11. Dynamics wording beyond the registered one, used only if it occurs: "regular"; "singular for part of the Planck range of the matter density".

**Independent check: changes from the registered description**

12. Integrator: modified midpoint with Richardson extrapolation (fixed step 1/8 in `N`, shrinking to a quarter of the distance to a pole), not a Taylor-series method.
13. `X'`, `Y'` and `U + f` are integrated from their differential equations, written independently; their retarded integrals (eqs. 25, 26, 30 of arXiv:1902.08075) are evaluated by quadrature at `a` = 0.001, 0.1 and 1 as a cross-check (required agreement 1e-9), not used as the driver. The equations for `V` and `f` are the same scaled equations as in the main script, typed separately; their independence is in the integrator, the precision and the start.
14. Start at `N = -30` instead of `-45`.
15. Additional pass conditions: the cross-check of item 13, the integrator's own error estimate below 1e-12, and the LambdaCDM growth values. Only the `z_i = 99` table is compared.
16. The check locates poles of `F + cV` only; if the main run reports a zero of `F`, the pole comparison will fail and will be reported as such.

**Lean replay**: the axiom listing is also screened for `sorryAx`, `ofReduceBool` and `trustCompiler`.

---

Amendment 2: private record monorepo#5405 comment 7432569099

## Amendment 2 to COSMOS-NONLOCAL-GROWTH-20261205 (after the first run, before the diagnostics it defines)

**First run** (worker, 2026-12-05 05:18:27 to 05:19:45 UTC, scripts at commit `5a474caa3e939f152d914b85ab1d3a31feed713e`; Lean replay 05:18:31 to 05:18:42 UTC, passed). Outcome by the registered rules, stated before anything else is computed:

- **S**: established. The coefficient is 6: `Psi / Psi_GR = (F + 8V) / [F (F + 6V)]`, as Ding and Deng print; Jackson and Bufalo's `2V` does not follow from the action. Both background equations carry `V X'^2`. 13 of 13 required identities hold.
- **R**: "unique" by the registered 1 percent rule. `V(0) = 0.35682` on branch A; the spread over A, Z(-16), Z(-30) is 0.23 percent. **My pre-estimate was wrong in size**: the free constant exists (`V(0)` is linear in `N_i`, slope -3.8e-5 per e-fold, R^2 = 0.9999999) but its effect today is tiny, because in the matter era the free solution grows as `a^1.5` while the forced solution grows as `a^3`.
- **Q1**: regular. No zero of `F` or of `F + 6V` for `0 <= z <= 99` on any branch or matter-density case; `F + 6V = 2.84` today.
- **Q2**: `Dchi2` between -1.02 and +0.37 in the nine cases: "not distinguished from a constant". The model's `f sigma8` is higher than LambdaCDM's by 19 percent at z = 0.15 and 2.4 percent at z = 1.48.
- **P1**: not reproduced as registered: `f` is negative today (`f = -0.861` at `Y = 16.59`), so `ln f` has no points. **P2**: not reproduced, same reason. **P3**: the pole of Ding and Deng at `N = -0.328` is not reproduced (no zero; `V = +0.360` at their inputs, they describe `V` as negative); their `|Gdot/G| = 0.717 H0` is reproduced (0.7172).
- Independent check: all 30 comparisons agree; integrator error estimate 1.5e-13; retarded integrals agree with the differential equations to 3e-14 or better. Constraint residual below 4e-12 at every epoch on every branch.
- Summary line as registered for "unique": the growth verdict is withheld until the difference between the published fits is explained.

**What I think explains the published fits** (hand derivation after seeing the result, to be tested by D1 and D2). In the matter era (`xi = -3/2`, `eps = OL a^3 / Om`): `X' = -2`, `Y' = 8/3`, `U + f = -(4/15) eps`, and the `V` equation becomes `V'' + (3/2) V' - (9/2) V = (9/10) eps` with the forced solution `V = +eps/10`. Then `U = (2/15) eps` and `f = -(2/5) eps`. Since `Y = (8/3) ln a + const`, this is `f = -exp[(9/8)(Y - Y0)]`: Deser and Woodard's exponential with slope 9/8 = 1.125 against their 1.1, but with a minus sign. At today's `Y` their fit gives 0.881 against my `|f| = 0.861`. Their eqs. 31 to 33 give the same sign as mine when I insert these matter-era values, so I read the missing sign as a slip in their fit formula, not a different model. For Ding and Deng: their printed eq. 3.9 has `d_N F / d_N X` in the source term where Deser and Woodard's eq. 33 has `g' / Y'`.

**Diagnostics registered now** (one new script, `nonlocal_growth_diagnostics.py`; no change to the scripts of the first run or to its result file):

- **D1**: branch A at Deser and Woodard's inputs: least-squares line of `ln(-f)` against `Y` over `z <= 1`, `z <= 5`, `z <= 20` (200 points equally spaced in `N`, where `f < 0`). "Magnitude reproduced" if any window gives slope within 0.1 of 1.1 and offset within 0.2 of 16.7 (the registered P1 tolerances applied to `-f`). Also: the redshift where `f` changes sign, and `V / eps` and `f / eps` at z = 30, 10, 3 against the matter-era values 1/10 and -2/5.
- **D2**: at Ding and Deng's inputs, branch Z(-16), the `V` equation with their printed source, `V'' + (3 + xi) V' + 12 (2 + xi)(X'/Y') V = -6 (2 + xi) F'/X'`: `V` today, zeros of `F + 6V` for `0 <= z <= 99`, the fits of `ln f` and `ln(-f)`. "Their pole reproduced from their printed equation" if a zero lies at `N = -0.328 +- 0.01`; "their fit reproduced" under the P2 tolerances.
- **Release of the growth verdict**: if D1 gives "magnitude reproduced", the function computed here is Deser and Woodard's own up to the sign in their fit formula, and the verdict of the unit is the registered labels of the first run: uniqueness "unique" (with the measured residual dependence stated), dynamics "regular", growth "not distinguished from a constant". If D1 fails, the verdict stays withheld. D2 only decides how the disagreement with Ding and Deng is described; the reason for Jackson and Bufalo's different fit stays open, since their paper gives no parameters.

Nothing here changes a tolerance or a threshold of the registration. The unit cannot give "validated alternative" under any outcome, as registered.
