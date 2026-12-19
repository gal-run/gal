import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftCoherentDualRootSum

theorem anchor_squared_deviation (r2 rb2 rd2 root2 b2 d2 dot : ℝ) :
    3*(rb2-root2)+3*(rd2-root2)+3*(r2-root2)-2*(b2+d2-dot) =
      3*rb2+3*rd2+3*r2-9*root2-2*b2-2*d2+2*dot := by
  sorry

theorem paired_return_radial_weights (D T R : ℝ) :
    D^6*T^2*(D+R*T^2)=D^7*T^2+R*D^6*T^4 := by
  sorry

theorem capped_root_power_summability (η : ℝ) (hη : η < 1/9) :
    -2+9*η < -1 ∧ -2+(17/2)*η < -1 ∧ -2+6*η < -1 := by
  sorry

theorem exact_large_radius_detuning (r a u s : ℝ) (h : s^2 = (r+a)^2+u^2) :
    (s-r-a)*(s+r+a)=u^2 := by
  sorry

theorem relative_rotation_carrier (a b : ℤ) :
    (2*b-1)-(2*a-1)=2*(b-a) := by
  sorry

theorem anchored_integer_carrier (a b c d : ℤ) :
    (2*a-1)+(2*b-1)+(2*c-1)+3*(2*d-1)=2*(a+b+c+3*d-3) := by
  sorry

theorem anchored_carrier_range (a b c d : ℤ)
    (ha : 0 ≤ a ∧ a ≤ 1) (hb : 0 ≤ b ∧ b ≤ 1)
    (hc : 0 ≤ c ∧ c ≤ 1) (hd : 0 ≤ d ∧ d ≤ 1) :
    -3 ≤ a+b+c+3*d-3 ∧ a+b+c+3*d-3 ≤ 3 := by
  sorry

theorem high_total_source_power (γ ν : ℝ) (h : 7/2-9*γ/2 < 2*ν) :
    3-4*γ+(1-γ)/2-2*ν < 0 := by
  sorry

end ImaginedCosmos.Census.GftCoherentDualRootSum
