# Can a formula in electron and electromagnetic constants name the vacuum density?

Registered protocol: [ELECTRON-FORMULA-PROTOCOL.md](ELECTRON-FORMULA-PROTOCOL.md). This is the first unit of the new-idea screen the founder chose on 2026-12-01. It does not predict the observed acceleration scale, and no candidate passes the screen.

## The screen

A candidate must (1) name the scale from measured non-gravitational physics, with no number left to fit; (2) say why an added constant vacuum energy does not simply add to it; (3) come with a test that existing or planned measurements can fail. The census ([THEORY-CENSUS.md](THEORY-CENSUS.md)) and the 59 idea families already worked through in this directory show how candidates fail: the scale is put in by hand, an added vacuum energy passes straight through, or the dynamics cannot hold a steady acceleration.

| Candidate | Gate 1: scale named | Outcome |
| --- | --- | --- |
| Beck's electron formula, ρ = (1/8π) G (m_e/α)⁶ c⁴/ħ⁴ | Yes, no free number | Tested below |
| Planck density times exp(−2/α) | No: the result changes by many orders of magnitude with the energy at which the coupling is read, and the prefactor is free | Fails gate 1 |
| Weak scale squared over the Planck mass | No: fixed exponents miss the observed scale by orders of magnitude; fitting needs a free mass (census row 27) | Fails gate 1 |
| De Sitter entropy set equal to a counted quantity (photons, baryons) | No: the count depends on the epoch of observation | Fails gate 1 |
| Padmanabhan's information count (arXiv:1302.3226) | Conditional: needs the energy scale of inflation, which is not measured | Not testable now |
| A variable Λ fixed by the age of the universe (Barrow and Shaw) | No: the age is the input. Its curvature prediction would be a separate test; not source-checked here | Fails gate 1 |
| Selection among many universes | Gives a probability range, not a number | Statistical; outside the screen |
| Neutrino, weak-instanton, QCD and hidden-sector scales | — | Already census rows 19, 20, 29 to 35 |

Only the first row names a number. It has no mechanism (its author says so) and no answer to gate 2, so it could never by itself meet the completion condition; the test below asks only whether its number is right and whether a match would mean anything.

## Result

**The number.** With CODATA 2022 constants the formula gives 4.0961 GeV/m³ (SI and natural-unit routes agree to 1e-9; theory uncertainty 9.0e-05 from G).

**Against two calibrations of a constant vacuum in a flat universe.**

| Calibration | Observed (GeV/m³) | Formula / observed | z |
| --- | --- | --- | --- |
| Planck 2018 base ΛCDM | 3.273 ± 0.087 | 1.251 | +9.4 |
| Pantheon+ supernovae with the SH0ES ladder | 3.781 ± 0.153 | 1.083 | +2.1 |

Registered verdict: **excluded on one calibration.** The formula is 9.4σ above the Planck value and 2.1σ above the distance-ladder value. The two calibrations themselves differ by 15% in density, which is the Hubble tension restated; the formula sits above both.

**Would a match be evidence?** No. The registered language (one power of G, six powers of mass from the electron, muon, charged pion and proton, a power of α from −8 to 8, and eleven simple prefactors) has 6,358 members, 748 of them with a single mass.

| | Planck | Ladder |
| --- | --- | --- |
| Members closer than Beck's | 30 | 10 |
| of which single-mass | 3 | 1 |
| Members inside ±2σ | 8 | 10 |
| Beck's rank by closeness | 31 | 11 |

The registered expectation (at least five as close on each calibration, Beck's own member included) held. Single-mass examples that do better: 2 α⁴ G m_p⁶ is within 3.2% of the Planck value, and (1/4π) α G m_π⁶ is within 0.9% of the ladder value. Neither means anything. At the present precision of a few percent, with the two calibrations 15% apart, formulas of this kind match by chance.

## What this sets for the screen

A formula's closeness is not evidence at any precision now available. A new candidate has to bring what these do not: a mechanism that answers gate 2, or a second, independent prediction. That is the bar for the next candidates.

## Disclosure and deviations

Before registering I had estimated by hand that the formula gives about 4.1 GeV/m³, about 25% above the Planck value and about 2σ above the ladder value; the registration says so. No deviations from the registered rule, calibrations or language. The screen table's entries other than the first row are assessments, not registered tests.

## Verification

`python/electron_formula_checks.py` (standard library only) computes the density in SI units with 40-digit decimal arithmetic and again in natural units with floats, builds the language by log sums, checks that Beck's member reproduces the SI value and that no member is listed twice, and writes `results/electron-formula.json`. No Lean module: the unit has no theorem.

    python3 verification/python/electron_formula_checks.py

Sources: Beck, Physica A 388, 3384 (arXiv:0810.0752); Planck 2018 results VI (arXiv:1807.06209); Brout et al., Pantheon+ (arXiv:2202.04077). No DESI or Euclid data.
