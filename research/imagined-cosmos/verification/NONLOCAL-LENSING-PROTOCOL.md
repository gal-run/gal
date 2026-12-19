# Protocol of the nonlocal-lensing test (texts as posted)
Registration and one amendment, posted on pull request 5518, both before any run. The texts below are the posted ones.

---

Registration: private record monorepo#5518 comment 7566377757

## Registration: COSMOS-NONLOCAL-LENSING-20261209

Registered before any script of this unit exists or runs. Research-only; no reserved data [GATE: founder data freeze: Euclid and DESI held-out data are reserved]. This does not claim that dark energy is solved; survivors stay 0 unless the registered rule below says otherwise. Started by the agent under the founder's standing directions for this loop ("New-idea screening", "Attack the cancellation"; "We need to break this mystery", 2026-12-04) and his words of 2026-12-09, "continue the research".

### What is tested

The same model as unit COSMOS-NONLOCAL-GROWTH-20261205 (merged in #5518): Deser and Woodard's 2019 nonlocal gravity ([arXiv:1902.08075](https://arxiv.org/abs/1902.08075)) with `f` reconstructed so that the expansion is exactly LambdaCDM. That unit found the growth regular and not distinguished from a constant by SDSS DR16, and gravity on matter today 1.78 times that of general relativity. Its result names weak lensing as the natural next test. This unit computes the lensing the model predicts, with nothing refitted, and compares it with the measured lensing of the microwave background and with cosmic shear.

From the potentials established in that unit, `Psi/Psi_GR = (F + 8V)/[F (F + 6V)]` and `Phi/Phi_GR = (F + 4V)/[F (F + 6V)]`, the lensing potential is `(Phi + Psi)/(Phi + Psi)_GR = Sigma = 1/F`, independent of `V`. Today `F = 0.7020`, so `Sigma = 1.42`. The light-bending enhancement multiplies the growth enhancement.

### Prior work read

- INSPIRE lists 66 records citing arXiv:1902.08075 (titles and abstracts read 2026-12-05 and 2026-12-09). The lensing papers among them treat black holes (arXiv:2601.16572, 2604.13223) or the solar system (arXiv:2511.07981). I found no computation of the cosmological lensing potential, of CMB lensing or of cosmic shear for the 2019 model. Work on the original 2007 model, which has a different `f` and no `V`, was not reread for this unit.
- Measurements, numbers as quoted in the abstracts (read 2026-12-09): Planck 2018 lensing ([arXiv:1807.06210](https://arxiv.org/abs/1807.06210), A&A 641, A8), lensing alone, `sigma8 Om^0.25 = 0.589 +- 0.020`, multipoles `8 <= L <= 400`. KiDS-1000 cosmic shear ([arXiv:2007.15633](https://arxiv.org/abs/2007.15633), A&A 645, A104), `S8 = 0.759 (+0.024, -0.021)`. DES Y3 cosmic shear ([arXiv:2105.13543](https://arxiv.org/abs/2105.13543), [2105.13544](https://arxiv.org/abs/2105.13544)), fiducial `S8 = 0.759 (+0.025, -0.023)`. DES Y3 + KiDS-1000 joint ([arXiv:2305.17173](https://arxiv.org/abs/2305.17173)), `S8 = 0.790 (+0.018, -0.014)`. `S8 = sigma8 (Om/0.3)^0.5` throughout. No DESI and no Euclid data.

### Inputs

Planck 2018 TT,TE,EE+lowE (Table 2 of [arXiv:1807.06209](https://arxiv.org/abs/1807.06209)), as in the previous unit: `Om = 0.3166`, `H0 = 67.27`, `sigma8 = 0.8120`, `Or h^2 = 4.184e-5`; for the shape of the linear power spectrum `Ob h^2 = 0.02236`, `n_s = 0.9649`. The model's background, `F(z)` and the growth `delta(z)` from `z_i = 99` are taken from the merged `nonlocal_growth.py` (branch A, Planck inputs) without changes. Both models start at `z = 99` with the same amplitude; LambdaCDM has `sigma8 = 0.8120` today. Above `z = 99` the ratio of the models is set to 1 (`|F - 1|` at `z = 99` is reported).

### Items

**S (symbolic).** SymPy 1.14.0 from the solved order-`k^2` perturbations of the previous unit (`results/nonlocal-growth-identities.json`): `(Phi + Psi) F = 2 S_GR`, hence `Sigma = 1/F`. Lean: from `Psi F (F + 6V) = S (F + 8V)`, `Phi F (F + 6V) = S (F + 4V)`, `F != 0`, `F + 6V != 0` prove `(Psi + Phi) F = 2 S`. Any other result: "lensing potential not established", and C and W are not run.

**C (CMB lensing, the primary test).** Limber, linear theory: `C_L^kk = (9/4) Om^2 (H0/c)^4 int dchi [(chi* - chi)/chi*]^2 / a^2 Sigma^2 P(k = (L + 1/2)/chi, z)` with `P(k, z) = P0(k) [delta(z)/delta_LCDM(0)]^2 sigma8^2` and `P0` the Eisenstein-Hu no-wiggle shape with `n_s`. `z* = 1090`. `R(L) = C_L(model)/C_L(LambdaCDM)` on the identical background, for every integer `8 <= L <= 400`. The model's lensing amplitude as a general-relativity analysis would read it: `P_model = 0.6091 sqrt(R_min)`, where `0.6091 = 0.8120 x 0.3166^0.25` is the Planck LambdaCDM value and `R_min` the smallest `R(L)` in the range (the choice least unfavourable to the model). `n_C = (P_model - 0.589) / 0.0211`, where 0.0211 adds the measurement error 0.020 and the Planck error of `sigma8 Om^0.25` (0.0068, from 0.0073 on `sigma8` and 0.0084 on `Om`) in quadrature. LambdaCDM itself gives `n_C = 0.95`.

**W (cosmic shear, linear theory).** Same construction for a source distribution `n(z) ~ z^2 exp[-(z/z0)^1.5]` with median redshift 0.5, 0.7 and 0.9 (`z0` set numerically so that the median has that value), single source bin, `100 <= l <= 1000`. `S8_model = 0.8342 sqrt(R_min)` over the three medians and all `l`, with `0.8342 = 0.8120 (0.3166/0.3)^0.5`. `n_W = (S8_model - S8_obs) / sqrt(sigma_obs^2 + 0.016^2)` with the upper error of each measurement and Planck's 0.016 on `S8`. Reported for KiDS-1000, DES Y3 and the joint value; the label uses the joint value.

**Reported, not a gate.** `Sigma(z)`, `delta(z)/delta_LCDM(z)` and `Sigma^2 [delta/delta_LCDM]^2` at `z` = 0, 0.25, 0.5, 1, 2, 3, 5; the model's `sigma8` today; `R(L)` at `L` = 8, 40, 100, 200, 400 and its mean over the range; `R_W` per median at `l` = 100, 300, 1000. Controls: the BBKS shape instead of Eisenstein-Hu; `z*` = 1080 and 1100; `z_i` = 49.

### Labels

For `n` = `n_C` (CMB lensing) and `n` = `n_W` (cosmic shear, joint value):
- `n >= 5`: "excluded by CMB lensing" / "excluded by cosmic shear in linear theory"
- `3 <= n < 5`: "disfavoured by ..."
- `2 <= n < 3`: "in tension with ..."
- `n < 2`: "consistent with ..."

### Verdict rule

1. S fails: "lensing potential not established".
2. Otherwise two parts: the CMB lensing label, then the cosmic-shear label with the words "linear theory, no screening".
3. "Validated alternative" is not available from this unit under any outcome: `f` encodes the measured dark-energy fraction, so the acceleration scale is an input.

Limits stated in advance: the quasi-static equations are used down to `L = 8`, where the modes are within a factor of ten of the horizon; cosmic shear measurements use nonlinear scales, where an unscreened model would be expected to deviate more than in linear theory and a screened one less, and no screening mechanism is computed; the Planck temperature spectra that fix `sigma8` are themselves lensed, and the model would change that lensing too; the source distribution is a single analytic bin, not the surveys' own.

### Independent check

A second script that imports nothing from the main script and nothing from SciPy: the background and growth from the merged mpmath reconstruction (`nonlocal_growth_checks.py`, its own integrator from `N = -30`), and its own Limber integrals by mpmath quadrature at 30 digits. Required agreement with the main run: `R(L)` at `L` = 8, 40, 100, 200, 400 and `R_W` at the three medians and `l` = 100, 300, 1000 to 1e-6 relative; `Sigma(0)` to 1e-8 relative.

### Hand estimates before any code

From the published `F(0) = 0.702` and the `fsigma8` ratios of the previous unit (1.195 at z = 0.15, 1.024 at z = 1.48), and `F - 1` roughly following the dark-energy fraction: `Sigma` about 1.42, 1.2, 1.1, 1.03 at z = 0, 0.5, 1, 2; the model's `sigma8` today about 0.88 (ratio 1.08). CMB lensing: `R_min` about 1.10 to 1.20, so `P_model` about 0.64 to 0.67 and `n_C` about 2.4 to 3.7, between "in tension" and "disfavoured". Cosmic shear: `R_min` about 1.7 to 1.9, `S8_model` about 1.09 to 1.15, `n_W` above 12 against the joint value: "excluded by cosmic shear in linear theory". I am least sure of the CMB number, which depends on how much of the kernel lies at z below 1.

### What would change my mind

- `Sigma` not equal to `1/F`: the previous unit's potentials would be wrong, and this unit stops.
- `n_C < 2`: lensing of the microwave background, the cleanest of the two tests, would not discriminate, and the cosmic-shear result would rest on the linear-theory and no-screening assumptions alone.
- A method change after this point is posted here as an amendment before the run it concerns.

Pre-run review: the scripts will be posted with their digests before the run. Multi-agent runs were turned off on 2026-12-09, so no reviewer agents read them this time; the independent check above is the review of the numbers.

---

Amendment 1: private record monorepo#5518 comment 7566547429

## Amendment 1 to COSMOS-NONLOCAL-LENSING-20261209 (before any run)

Posted before any script of this unit has run. Pre-run commit `2b7b657cd0b995ef0c5efb491854e1b0f4d114a8` on branch `cosmos-nonlocal-lensing-20261209`. The Lean module was compiled once on the worker as a probe (no output, no warning); no Python script has run.

sha256 of the files the run uses:

```
714b9450bc8cbad0cb2360b731b6d8d627370ebaaba98bf0f4fa86134f27a72c  python/nonlocal_lensing.py
970454afee63bb3ab32d7eb0285a803d4d8cc14bcaef5833f9aff3887f8d664c  python/nonlocal_lensing_checks.py
107c5ea396ca26e3bfd0abffab27ae2d8a714b10609c39b1ef3b00c3af7dfc0c  python/nonlocal_lensing_identities.py
5c74229217ac23eb9ef3e200d3d1052a8d93b72be62da56f785a59b768d7062c  lean/NonlocalLensing.lean
8d0b66a83f83b02fba62a6364e53ccce186b00e6479937bae111640a8d701dfe  scripts/nonlocal_lensing_replay.sh
bfdb4d22e074e2115f13e7e8dfc8186d0d392d42d765c890abea736cf403f9de  python/nonlocal_growth.py            (merged, unchanged)
81e67fe9ca3644af58c1cf8a7b54a1970b2446c2e0eba886dafa11eb9953d180  python/nonlocal_growth_checks.py     (merged, unchanged)
250faa8fc972553bf5cb7452f3c461175aec85835f5246a1b359456779e8d10e  results/nonlocal-growth-identities.json (merged)
```

What the scripts do where the registration left room:

1. Above `z_i` both models have `delta = a`; above `z = 99`, `Sigma = 1`. For the control `z_i = 49`, `Sigma = 1/F` is kept between `z = 49` and 99.
2. Main run: Gauss-Legendre, 8 nodes per segment; segments of width `ln(100)/295` in `N` from `z = 99` to today and 64 equal segments from `z*` to `z = 99`. Distances by adaptive quadrature (relative 1e-13). Cosmic shear: the integral of `n/chi` above each node by adaptive quadrature on a cubic spline of `chi` (24,001 points to `z = 12`); lens nodes stop at `z = 6`.
3. Independent check: 6-node Gauss-Legendre with its own nodes (148 segments in `N` below `z = 99`, 48 above; 240 segments in `z` for the source integral), the growth integrated jointly with the background by the merged mpmath integrator, distances by mpmath quadrature.
4. Item S uses the time-time and trace-free equations as recorded by the previous unit. It checks `Sigma = 1/F` with the recorded `dU`, and also that `Phi + Psi = -src a_s^2 / F` holds with `dU` and `dY` left free. It confirms the previous unit's two potentials and has two controls that must fail.
5. Lean, 3 theorems: `lensing_sum` (from the two metric equations alone, whatever `dU`), `sigma_eq` (`Sigma = 1/F` for `F, S != 0`), `sigma_gt_one` (`1 < 1/F` for `0 < F < 1`). Replay as before: fresh build, separate kernel replay, missing-theorem control.
6. `R_min` for the cosmic-shear label is the smallest over the three medians and every integer `100 <= l <= 1000`; for CMB lensing over every integer `8 <= L <= 400`.

No tolerance, label or input of the registration changes.
