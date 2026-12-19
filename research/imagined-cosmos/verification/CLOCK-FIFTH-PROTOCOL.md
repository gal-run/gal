# Clock fifth-derivative protocol

Registered on 2026-12-01 at 13:52 Israel time, before any proof build or numerical run, as private record monorepo#5380 comment 7310289383. The text below is that comment, unchanged.

## Does a fifth clock derivative choose between the two vacua?

Registered 2026-12-01, before any proof build or numerical run. Disclosure: I worked the algebra below by hand before writing this, so the conjectures are informed by that sketch; nothing has been checked by Lean, SymPy or arithmetic on the worker yet.

**Setting.** Two universes of the homogeneous Li–Miao optical equation share dust m and curvature k and agree in a, H, q, j and s at one event, with vacuum terms b ≠ b′, positive couplings γ, γ′ and inverse horizon lengths x = 1/u, y = 1/u′. The merged result shows such pairs are common.

**Conjectures to prove or refute.**
1. The horizon moment differences γ′yⁿ − γxⁿ for n = 2, 3, 4 are fixed multiples of b′ − b, and the fifth radial derivatives also agree if and only if the n = 5 difference equals (3vw + a j₃)(b′ − b)/6, where v, w, j₃ are the first three radial derivatives.
2. If the fifth derivatives agree and q ≠ −1, the two horizons are tied to the clock alone: x + y = aH(4 + 3q − j)/(4(1+q)) and xy = (x+y)aH − a²H²(2−q)/3.
3. So the fifth derivative separates the two vacua except on that surface. In the registered 2,000-universe sample (same seed as before) I expect every one of the two-vacua pairs to differ in the fifth derivative.
4. The exception is not empty. Claimed explicit pair, flat, with the same positive dust m = 64/81 at a = H = 1: (b = 20/81, γ = 1, u = 3) and (b′ = 37/162, γ′ = 16/27, u′ = 2). I claim they share q = 0, j = 2/3, the snap and the fifth derivative, with vacuum terms differing by H²/54.

Refutation: Lean rejects any of 1, 2 or 4; the independent SymPy differentiation disagrees with the fifth-derivative expression; a sampled pair has equal fifth derivatives (relative 1e-30 in 50-digit arithmetic) without satisfying conjecture 2; or the explicit pair fails any of the four equalities in exact rational arithmetic.

**Checks.** Lean 4.36.0 with Mathlib: fresh build, kernel replay, axiom audit, missing-theorem control, including a proof that the fifth expression is the derivative of the fourth along the ray. Independent SymPy differentiation and exact rational evaluation of the pair. The sample at 50 digits, reporting the smallest relative fifth-derivative gap. I will also report, without a prediction, whether the explicit pair still agrees at the sixth derivative.

**Scope.** No data are used. This cannot predict the observed acceleration scale. Euclid and DESI data stay reserved.
