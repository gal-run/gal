# Does a fifth clock derivative choose between the two vacua?

Registered protocol: [CLOCK-FIFTH-PROTOCOL.md](CLOCK-FIFTH-PROTOCOL.md). This does not predict the observed acceleration scale. It follows [CLOCK-VACUUM.md](CLOCK-VACUUM.md): with dust and curvature known, a clock measurement through snap leaves at most two vacuum terms, and both are often admissible.

## Result

Take two universes of the optical equation a'' = m/2 + 2 b a³ − k a + γ a/u² that share dust m and curvature k and agree in a, H, q, j and s at one event, with vacuum terms b ≠ b′, positive couplings γ, γ′ and inverse horizon lengths x = 1/u, y = 1/u′. Write v, w, j₃ for the first three radial derivatives.

1. Agreement through the fourth derivative fixes the horizon moment differences:

       γ′y² − γx² = −2a² (b′ − b),
       γ′y³ − γx³ = 2 a v (b′ − b),
       γ′y⁴ − γx⁴ = −(2/3)(v² + a w)(b′ − b).

   The fifth derivatives also agree if and only if γ′y⁵ − γx⁵ = (3vw + a j₃)(b′ − b)/6.

2. If they do agree and q ≠ −1, the two horizons are tied to the clock alone:

       x + y = aH (4 + 3q − j) / (4(1+q)),
       x y = (x + y) aH − a²H² (2 − q)/3.

3. So the fifth derivative separates the two vacua except on that surface. In the registered sample of 2,000 random universes, all 667 two-vacua pairs differ in the fifth derivative. The smallest relative gap is 1.0e-5.

4. The exception is not empty. At a = H = 1, flat, with the same positive dust m = 64/81:

   | | b | γ | u |
   | --- | --- | --- | --- |
   | Universe 1 | 20/81 | 1 | 3 |
   | Universe 2 | 37/162 | 16/27 | 2 |

   Both have second radial derivative 1, third −5/3, fourth 43/9 and fifth −1219/81, that is q = 0 and j = 2/3 with equal snap and equal fifth derivative. Their vacuum terms differ by H²/54. They part at the sixth derivative: 13493/243 against 13463/243.

A fifth clock derivative therefore usually, but not always, chooses between the two vacua. On the exceptional surface the next derivative is needed. The earlier theorem on whole histories ([CURVED-OPTICS.md](CURVED-OPTICS.md)) already rules out agreement at every order outside flat, dust-free de Sitter.

## Deviations from the registration

None in the tests or tolerances. As disclosed in the registration, the algebra was sketched by hand before it was registered. The independent check verifies the gap identity of the Lean module numerically in the sample, in addition to the registered items.

## Verification

* Lean 4.36.0 with Mathlib, `lean/ClockFifth.lean` (SHA-256 6911018f2c94052fa58e027df599c8d165e89a3007efbe729a2f5303309a500f): fresh build, separate kernel replay and a missing-theorem control passed. Seven declarations, axioms `propext`, `Classical.choice`, `Quot.sound` only. `fifth_is_derivative` proves that the fifth expression is the derivative of the fourth along the ray; `moment_differences`, `fifth_gap` and `fifth_match_iff` give statement 1; `exceptional_relations` and `exceptional_clock` give statement 2; `exceptional_pair` is statement 4.
* `python/clock_fifth_checks.py`: SymPy differentiates the equation along the ray to sixth order without using the Lean expressions, evaluates the explicit pair in exact rational arithmetic, and measures the fifth-derivative gap in the 50-digit sample (gap identity residual at most 3.6e-45).

Reproduce, inside the pinned environment:

    (cd tool/mathlib && lake env bash verification/scripts/clock_fifth_replay.sh)
    python3 verification/python/clock_fifth_checks.py

## What remains open

An independent prediction of the acceleration scale. Within this model, the clock route is now mapped through fifth order; its observational use is blocked by precision, as measured in [CLOCK-VACUUM.md](CLOCK-VACUUM.md). No data were used here, and Euclid and DESI data stay reserved.
