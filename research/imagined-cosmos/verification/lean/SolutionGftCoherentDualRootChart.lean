import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftCoherentDualRootChart

theorem projected_angular_rotation (s c a b : ℝ) :
    (s*a+c*b)^2+(-c*a+s*b)^2 = (s^2+c^2)*(a^2+b^2) := by
  ring

theorem projected_first_coordinate (s c x y B : ℝ)
    (hB : B ≠ 0) (hB2 : B^2 = s^2+c^2) :
    s*((s*x-c*y)/B)+c*((c*x+s*y)/B) = B*x := by
  field_simp
  rw [hB2]
  ring

theorem projected_second_coordinate (K c T ψ η : ℝ) (hη : η = c*T) :
    -K*c*T*ψ = -K*η*ψ := by
  rw [hη]
  ring

theorem rescaled_sinc_positive_derivative (root correction : ℝ)
    (hroot : 0 < root) (hcorrection : 0 ≤ correction) :
    root ≤ root+correction ∧ 0 < root+correction := by
  constructor <;> linarith

theorem total_angular_phase_gap (r ell rSlope : ℝ) (hr : 0 < r)
    (h : -(r/2) ≤ ell*rSlope) :
    r/2 ≤ r+ell*rSlope ∧ 0 < r+ell*rSlope := by
  constructor <;> linarith

theorem anchored_product_bound (a b c d M : ℝ)
    (ha : 0 ≤ a ∧ a ≤ M) (hb : 0 ≤ b ∧ b ≤ M)
    (hc : 0 ≤ c ∧ c ≤ M) (hd : 0 ≤ d ∧ d ≤ M) :
    a*b*c*d ≤ M^4 := by
  have hM : 0 ≤ M := ha.1.trans ha.2
  have hab := mul_le_mul ha.2 hb.2 hb.1 hM
  have habc := mul_le_mul hab hc.2 hc.1 (mul_nonneg hM hM)
  have habcd := mul_le_mul habc hd.2 hd.1 (mul_nonneg (mul_nonneg hM hM) hM)
  convert habcd using 1 <;> ring

theorem growing_root_family_scale (β ε ν : ℝ)
    (h : 4*ν+13*ε < 5*β) :
    4*ν+4*ε+3*(3*ε)-5*β < 0 := by
  linarith

theorem all_angle_deep_root_scale (β ε ζ : ℝ)
    (h : 1+6*ε+ζ < 5*β) :
    (1+2*ε)+2*ε+(-1/2+ε)+(1/2+ε+ζ)-5*β < 0 := by
  linarith

end ImaginedCosmos.Census.GftCoherentDualRootChart
