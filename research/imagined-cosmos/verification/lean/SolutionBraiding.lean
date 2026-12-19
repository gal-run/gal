import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-!
# A self-tuning kinetic gravity braiding branch

We use Bernardo (arXiv:2101.00965v2), equations 35, 46, 69, 76–77 and 129–135.
Reduced Planck mass is one. On the positive-velocity branch let `u = φ̇ > 0`,
`X = u²/2`. An action `R/2 + K(X) − G(X) □φ` is specified by `K` and `G` as
functions of `u`. Since `dX/du = u`, `K_X = (dK/du)/u`. The shift current is
`J = dK/du + 3 H u dG/du`, and the vacuum-only Friedmann constraint is
`3H² = ρ − K + uJ`. We use the supplied quadratic coefficients evaluated at
constant `H = h` and constant `u`. Write `s = log u_ref` for the logarithm of
an arbitrary positive reference velocity, in fixed units.
-/

namespace ImaginedCosmos.Census.Braiding

noncomputable def logK (a s : ℝ) : ℝ → ℝ := fun u => 2 * a * (s - Real.log u)

noncomputable def logG (a h : ℝ) : ℝ → ℝ := fun u => -(2 * a / (3 * h)) * u⁻¹

noncomputable def scalarCurrent (a s h H u : ℝ) : ℝ :=
  deriv (logK a s) u + 3 * H * u * deriv (logG a h) u

noncomputable def slopeX (a s u : ℝ) : ℝ := deriv (logK a s) u / u

noncomputable def gradientCoeff (a s h u : ℝ) : ℝ :=
  -(slopeX a s u * (u ^ 2 * slopeX a s u + 6 * h ^ 2)) / (18 * h ^ 2)

noncomputable def kineticCoeff (a s h u : ℝ) : ℝ :=
  u ^ 2 * slopeX a s u ^ 2 / (6 * h ^ 2)

def vacuumBranch (a s h rho H u : ℝ) : Prop :=
  0 < u ∧ scalarCurrent a s h H u = 0 ∧
    3 * H ^ 2 = rho - logK a s u + u * scalarCurrent a s h H u

/-- Fixed exponential amplitude caps the screened density, and equation 135 has a counterexample. -/
theorem exponential_fixed_cap (c D h X rho : ℝ) (hc : 0 < c) (hD : 0 < D) (hX : 0 < X)
    (constraint : rho = 3 * h ^ 2 + c * Real.exp (-(X / D))) :
    rho < 3 * h ^ 2 + c ∧ (1 + (100 - 1) * Real.log (Real.exp (-1)) : ℝ) < 0 := by
  constructor
  · have hNeg : -(X / D) < 0 := neg_neg_of_pos (div_pos hX hD)
    have hExp : Real.exp (-(X / D)) < 1 := by simpa using Real.exp_lt_exp.mpr hNeg
    have hLt := mul_lt_mul_of_pos_left hExp hc
    rw [constraint]
    linarith
  · rw [Real.log_exp]
    norm_num

/-- The actual derivatives give the shift current and the kinetic-density slope. -/
theorem logarithmic_current (a s h H u : ℝ) (hh : 0 < h) (hu : 0 < u) :
    scalarCurrent a s h H u = (2 * a / u) * (H / h - 1) ∧
      slopeX a s u = -(2 * a) / u ^ 2 := by
  have hLog := Real.hasDerivAt_log hu.ne'
  have hKRaw := HasDerivAt.const_mul (2 * a) (HasDerivAt.sub (hasDerivAt_const u s) hLog)
  have hK : deriv (logK a s) u = -(2 * a) / u := by
    have hDeriv := hKRaw.deriv
    change deriv (logK a s) u = 2 * a * (0 - u⁻¹) at hDeriv
    rw [hDeriv]
    ring
  have hGRaw := HasDerivAt.const_mul (-(2 * a / (3 * h))) (hasDerivAt_inv hu.ne')
  have hG : deriv (logG a h) u = 2 * a / (3 * h * u ^ 2) := by
    have hDeriv := hGRaw.deriv
    change deriv (logG a h) u = -(2 * a / (3 * h)) * (-(u ^ 2)⁻¹) at hDeriv
    rw [hDeriv]
    field_simp [hh.ne', hu.ne']
  constructor
  · unfold scalarCurrent
    rw [hK, hG]
    field_simp [hh.ne', hu.ne']
    ring
  · unfold slopeX
    rw [hK]
    field_simp [hu.ne']

/-- Every finite vacuum density has one zero-current branch point with positive velocity. -/
theorem logarithmic_vacuum_branch (a s h rho H u : ℝ) (ha : 0 < a) (hh : 0 < h) :
    vacuumBranch a s h rho H u ↔
      H = h ∧ u = Real.exp (s - (rho - 3 * h ^ 2) / (2 * a)) := by
  have hTwo : (2 : ℝ) * a ≠ 0 := mul_ne_zero (by norm_num) ha.ne'
  constructor
  · rintro ⟨hu, hJ, hFriedmann⟩
    have hProduct := (logarithmic_current a s h H u hh hu).1.symm.trans hJ
    have hSub := (mul_eq_zero.mp hProduct).resolve_left (div_ne_zero hTwo hu.ne')
    have hDiv : H / h = 1 := by linarith
    have hH : H = h := by
      calc
        H = (H / h) * h := (div_mul_cancel₀ _ hh.ne').symm
        _ = h := by rw [hDiv, one_mul]
    rw [hJ, mul_zero, add_zero, hH, logK] at hFriedmann
    have hResid : rho - 3 * h ^ 2 = 2 * a * (s - Real.log u) := by linarith
    have hLog : Real.log u = s - (rho - 3 * h ^ 2) / (2 * a) := by
      rw [hResid]
      field_simp [ha.ne'] <;> ring
    exact ⟨hH, (Real.exp_log hu).symm.trans (congrArg Real.exp hLog)⟩
  · rintro ⟨hH, hU⟩
    subst H
    subst u
    let v := Real.exp (s - (rho - 3 * h ^ 2) / (2 * a))
    have hv : 0 < v := Real.exp_pos _
    have hJ : scalarCurrent a s h h v = 0 := by
      rw [(logarithmic_current a s h h v hh hv).1, div_self hh.ne', sub_self, mul_zero]
    change vacuumBranch a s h rho h v
    refine ⟨hv, hJ, ?_⟩
    rw [hJ, mul_zero, add_zero, logK]
    dsimp [v]
    rw [Real.log_exp]
    field_simp [ha.ne'] <;> ring

/-- The scalar quadratic signs on the de Sitter branch give an exact amplitude interval. -/
theorem logarithmic_quadratic_signs (a s h u : ℝ) (ha : 0 < a) (hh : 0 < h) (hu : 0 < u) :
    (0 < gradientCoeff a s h u ↔ a < 3 * h ^ 2) ∧ 0 < kineticCoeff a s h u := by
  have hSlope := (logarithmic_current a s h h u hh hu).2
  have huSq : 0 < u ^ 2 := sq_pos_of_ne_zero hu.ne'
  have hScaled : u ^ 2 * (-(2 * a) / u ^ 2) = -(2 * a) := by field_simp [hu.ne']
  have hFactor : 0 < (2 * a) / u ^ 2 := div_pos (by positivity) huSq
  have hDen : 0 < (18 : ℝ) * h ^ 2 := by positivity
  constructor
  · unfold gradientCoeff
    rw [hSlope, hScaled]
    have hRewrite : -((-(2 * a) / u ^ 2) * (-(2 * a) + 6 * h ^ 2)) =
        ((2 * a) / u ^ 2) * (6 * h ^ 2 - 2 * a) := by ring
    rw [hRewrite]
    constructor
    · intro hPos
      have hProd : 0 < ((2 * a) / u ^ 2) * (6 * h ^ 2 - 2 * a) := by
        simpa only [zero_mul] using (lt_div_iff₀ hDen).mp hPos
      by_contra! hTooLarge
      have hInner : 6 * h ^ 2 - 2 * a ≤ 0 := by linarith
      exact (not_lt_of_ge (mul_nonpos_of_nonneg_of_nonpos hFactor.le hInner)) hProd
    · intro hOk
      exact div_pos (mul_pos hFactor (by linarith)) hDen
  · unfold kineticCoeff
    rw [hSlope]
    have hSlopeNeg : -(2 * a) / u ^ 2 < 0 := div_neg_of_neg_of_pos (by linarith) huSq
    exact div_pos (mul_pos huSq (sq_pos_of_ne_zero hSlopeNeg.ne)) (by positivity)

/-- A positive lower bound on admissible velocity implies a finite vacuum screening range. -/
theorem logarithmic_cutoff (a s h rho H u uMin : ℝ) (ha : 0 < a) (hh : 0 < h)
    (hMin : 0 < uMin) (hBranch : vacuumBranch a s h rho H u) :
    uMin ≤ u ↔ rho ≤ 3 * h ^ 2 + 2 * a * (s - Real.log uMin) := by
  have hu := ((logarithmic_vacuum_branch a s h rho H u ha hh).mp hBranch).2
  have hCompare : Real.exp (Real.log uMin) ≤ Real.exp (s - (rho - 3 * h ^ 2) / (2 * a)) ↔
      Real.log uMin ≤ s - (rho - 3 * h ^ 2) / (2 * a) := Real.exp_le_exp
  have hVelocity : uMin ≤ u ↔ Real.log uMin ≤ s - (rho - 3 * h ^ 2) / (2 * a) := by
    rw [hu]
    simpa only [Real.exp_log hMin] using hCompare
  have hDen : 0 < (2 : ℝ) * a := by positivity
  rw [hVelocity]
  constructor
  · intro hLog
    have hDiv : (rho - 3 * h ^ 2) / (2 * a) ≤ s - Real.log uMin := by linarith
    have hBound := (div_le_iff₀ hDen).mp hDiv
    linarith
  · intro hBound
    have hMul : rho - 3 * h ^ 2 ≤ (s - Real.log uMin) * (2 * a) := by linarith
    have hDiv := (div_le_iff₀ hDen).mpr hMul
    linarith

end ImaginedCosmos.Census.Braiding
