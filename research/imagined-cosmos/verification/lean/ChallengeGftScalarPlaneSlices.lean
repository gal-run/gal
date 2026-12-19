import Mathlib.Data.Real.Basic
namespace ImaginedCosmos.Census.GftScalarPlaneSlices

theorem plane_cross_normal (a b c d : ℝ) :
    ((a,b,(0 : ℝ)).2.1 * (c,d,(0 : ℝ)).2.2 -
      (a,b,(0 : ℝ)).2.2 * (c,d,(0 : ℝ)).2.1,
     (a,b,(0 : ℝ)).2.2 * (c,d,(0 : ℝ)).1 -
      (a,b,(0 : ℝ)).1 * (c,d,(0 : ℝ)).2.2,
     (a,b,(0 : ℝ)).1 * (c,d,(0 : ℝ)).2.1 -
      (a,b,(0 : ℝ)).2.1 * (c,d,(0 : ℝ)).1) = (0,0,a*d-b*c) := by
  sorry

theorem plane_height_phase (a b c d z : ℝ) :
    a*0+b*0+z*(a*d-b*c)=z*(a*d-b*c) := by
  sorry

theorem convex_path_lower (a b u lo : ℝ)
    (hu : 0 ≤ u) (hu' : u ≤ 1) (ha : lo ≤ a) (hb : lo ≤ b) :
    lo ≤ (1-u)*a+u*b := by
  sorry

theorem convex_path_upper (a b u hi : ℝ)
    (hu : 0 ≤ u) (hu' : u ≤ 1) (ha : a ≤ hi) (hb : b ≤ hi) :
    (1-u)*a+u*b ≤ hi := by
  sorry

theorem ladder_center_square (j m : ℝ) :
    j*(j+1)-m*(m+1) = (j+1/2)^2-(m+1/2)^2 := by
  sorry

theorem product_deficit_bound (a b : ℝ) (ha : a ≤ 1) (hb : b ≤ 1) :
    1-a*b ≤ (1-a)+(1-b) := by
  sorry

theorem rotor_height_phase (p m n : ℝ) :
    p*m - p*(m-n)/2 = p*(m+n)/2 := by
  sorry

theorem shifted_slice_support (z v lo hi half : ℝ)
    (hv : lo ≤ v ∧ v ≤ hi) (hz : -half ≤ z-v ∧ z-v ≤ half) :
    lo-half ≤ z ∧ z ≤ hi+half := by
  sorry

end ImaginedCosmos.Census.GftScalarPlaneSlices
