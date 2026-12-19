import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ImaginedCosmos.Census.GftSoftMoments

def taylorCoefficient (d : ℚ) : ℕ → ℚ
  | 0 => 1
  | n + 1 =>
    let r : ℚ := (n : ℚ) + 1
    taylorCoefficient d n * (d^2 - r^2) / (r*(2*r+1))

theorem character_taylor_first_three (d : ℚ) :
    taylorCoefficient d 1 = (d^2-1)/3 ∧
    taylorCoefficient d 2 = (d^2-1)*(d^2-4)/30 ∧
    taylorCoefficient d 3 = (d^2-1)*(d^2-4)*(d^2-9)/630 := by
  constructor
  · norm_num [taylorCoefficient] <;> ring
  constructor <;> norm_num [taylorCoefficient] <;> ring

theorem character_taylor_terminates (d k : ℕ) (hd : 0 < d) :
    taylorCoefficient (d : ℚ) (d+k) = 0 := by
  induction k with
  | zero =>
    cases d with
    | zero => simp at hd
    | succ n => simp [taylorCoefficient, Nat.cast_succ]
  | succ k ih => simp [Nat.add_succ, taylorCoefficient, ih]

theorem finite_fourth_cumulant_polynomial (D : ℚ) :
    (23/90-493*D/540+901*D^2/1350)-3*(7/36-5*D/36)^2 =
    307/2160-811*D/1080+6583*D^2/10800 := by ring

theorem normalized_chiral_variance (j : ℚ) (h : 2*j+1 ≠ 0) :
    ((7/36)*j*(j+1)+1/72) / (j+1/2)^2 = 7/36-5/(36*(2*j+1)^2) := by
  have hJ : j+1/2 ≠ 0 := by
    intro hz
    apply h
    calc
      2*j+1 = 2*(j+1/2) := by ring
      _ = 0 := by rw [hz]; ring
  have hrel : (2*j+1)^2 = 4*(j+1/2)^2 := by ring
  have hfrac : (5 : ℚ) / (36*(2*j+1)^2) = (5/144)/(j+1/2)^2 := by
    rw [hrel, div_div]
    congr 1 <;> ring
  rw [hfrac]
  apply eq_sub_iff_add_eq.mpr
  rw [←add_div]
  apply (div_eq_iff (pow_ne_zero 2 hJ)).mpr
  ring

theorem two_chirality_fourth_polynomial (D : ℚ) :
    2*(23/90-493*D/540+901*D^2/1350)+6*(7/36-5*D/36)^2 =
    797/1080-43*D/20+2611*D^2/1800 := by ring

theorem limiting_fourth_cumulant :
    (23/90 : ℚ) - 3*(7/36)^2 = 307/2160 ∧
    2*(23/90)+6*(7/36)^2-3*(7/18)^2 = 307/1080 := by norm_num

theorem fourth_cumulant_signs (D : ℚ) (hD : D ≤ 1/9) :
    (307/2160-811*(1/4)/1080+6583*(1/4)^2/10800 : ℚ) < 0 ∧
    0 < (307/2160-811*D/1080+6583*D^2/10800) := by
  constructor
  · norm_num
  · nlinarith [sq_nonneg D]

end ImaginedCosmos.Census.GftSoftMoments
