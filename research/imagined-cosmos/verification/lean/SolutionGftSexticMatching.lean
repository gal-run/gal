import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftSexticMatching

theorem opposite_vertex_two_contractions
    (remainingPhi remainingBar : ℕ)
    (hPhi : remainingPhi + 2 = 5) (hBar : remainingBar + 2 = 5) :
    remainingPhi = 3 ∧ remainingBar = 3 := by
  constructor <;> omega

theorem one_mode_wick_factor :
    (10 : ℕ) * 10 * 2 = 200 := by
  norm_num

theorem neutral_radial_force (x y r2 : ℝ) (h : r2 = x^2 + y^2) :
    (x^2 + y^2)^2*x = r2^2*x ∧ (x^2 + y^2)^2*y = r2^2*y := by
  rw [h]
  exact ⟨rfl, rfl⟩

theorem neutral_charge_source_vanishes (x y weight : ℝ) :
    x*(weight*y)-y*(weight*x) = 0 := by
  ring

theorem projected_sixth_order_shift
    (radius c1 c2 lower : ℝ) :
    (lower-c2*radius^6)-(lower-c1*radius^6) =
      -(c2-c1)*radius^6 := by
  ring

theorem nonzero_matching_shift (Z c1 c2 : ℝ)
    (hZ : Z ≠ 0) (hd : c1 ≠ c2) : 3*c1/Z ≠ 3*c2/Z := by
  intro heq
  have he := (div_left_inj' hZ).mp heq
  exact hd (by linarith)

theorem neutral_clock_energy_split
    (E2 lam C charge clock volumeFactor r H2 : ℝ)
    (hr : r ≠ 0) (hv : volumeFactor ≠ 0)
    (h : H2 = (4*clock^2/(9*volumeFactor^2*r^6)) *
      (E2*r^2 + lam*r^6/3 + C - charge^2/r^2)) :
    H2 = 4*clock^2*E2/(9*volumeFactor^2*r^4) +
      4*clock^2*lam/(27*volumeFactor^2) +
      4*clock^2*C/(9*volumeFactor^2*r^6) -
      4*clock^2*charge^2/(9*volumeFactor^2*r^8) := by
  rw [h]
  field_simp [hr,hv]
  <;> ring

theorem curvature_varies_at_fixed_matching (pi2 v2 G c1 c2 Z : ℝ)
    (hpi : 0 < pi2) (hv : 0 < v2) (hG : 0 < G)
    (hZ : 0 < Z) (hc : c1 < c2) :
    (4*G*pi2/(3*v2*Z))*c1 < (4*G*pi2/(3*v2*Z))*c2 := by
  exact mul_lt_mul_of_pos_left hc (div_pos (by positivity) (by positivity))

end ImaginedCosmos.Census.GftSexticMatching
