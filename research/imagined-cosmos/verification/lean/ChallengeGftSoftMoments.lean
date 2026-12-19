import Mathlib.Data.Real.Basic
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
  sorry

theorem character_taylor_terminates (d k : ℕ) (hd : 0 < d) :
    taylorCoefficient (d : ℚ) (d+k) = 0 := by
  sorry

theorem finite_fourth_cumulant_polynomial (D : ℚ) :
    (23/90-493*D/540+901*D^2/1350)-3*(7/36-5*D/36)^2 =
    307/2160-811*D/1080+6583*D^2/10800 := by
  sorry

theorem normalized_chiral_variance (j : ℚ) (h : 2*j+1 ≠ 0) :
    ((7/36)*j*(j+1)+1/72) / (j+1/2)^2 = 7/36-5/(36*(2*j+1)^2) := by
  sorry

theorem two_chirality_fourth_polynomial (D : ℚ) :
    2*(23/90-493*D/540+901*D^2/1350)+6*(7/36-5*D/36)^2 =
    797/1080-43*D/20+2611*D^2/1800 := by
  sorry

theorem limiting_fourth_cumulant :
    (23/90 : ℚ) - 3*(7/36)^2 = 307/2160 ∧
    2*(23/90)+6*(7/36)^2-3*(7/18)^2 = 307/1080 := by
  sorry

theorem fourth_cumulant_signs (D : ℚ) (hD : D ≤ 1/9) :
    (307/2160-811*(1/4)/1080+6583*(1/4)^2/10800 : ℚ) < 0 ∧
    0 < (307/2160-811*D/1080+6583*D^2/10800) := by
  sorry

end ImaginedCosmos.Census.GftSoftMoments
