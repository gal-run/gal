import Mathlib

/-! Flat FLRW, x=log(a/a₀), distances in c/H₀ and U=ȧ/ȧ₀. A radial photon gains dx/U
in comoving distance. Two forever-increasing expansion speeds can give opposite reach. -/
namespace LightReach
noncomputable section

theorem histories_match_now (k : ℝ) :
  (1+k*0 : ℝ)=(1+k*0/2)^2 ∧ k=k*(1+k*0/2) := by norm_num

theorem positive_accelerations (k x : ℝ) (hk : 0 < k) (hx : 0 ≤ x) :
    0 < k ∧ 0 < k*(1+k*x/2) := by
  constructor
  · exact hk
  · positivity

theorem first_speed_derivative (k x : ℝ) :
    HasDerivAt (fun y : ℝ => 1+k*y) k x := by
  simpa using ((hasDerivAt_id x).const_mul k).const_add 1

theorem second_speed_derivative (k x : ℝ) :
    HasDerivAt (fun y : ℝ => (1+k*y/2)^2) (k*(1+k*x/2)) x := by
  convert (((((hasDerivAt_id x).const_mul k).div_const 2).const_add 1).pow 2) using 1 <;>
    first | rfl | (simp only [id_eq]; ring)

theorem unbounded_ray_derivative (k x : ℝ) (hk : 0 < k) (hx : 0 ≤ x) :
    HasDerivAt (fun y : ℝ => Real.log (1+k*y)/k) (1/(1+k*x)) x := by
  have hp : 0 < 1+k*x := by positivity
  convert (((first_speed_derivative k x).log hp.ne').div_const k) using 1
  field_simp

theorem unbounded_reach (k d : ℝ) (hk : 0 < k) (hd : 0 ≤ d) :
    ∃ x : ℝ, 0 ≤ x ∧ Real.log (1+k*x)/k = d := by
  have h : 1 ≤ Real.exp (k*d) := Real.one_le_exp (mul_nonneg hk.le hd)
  refine ⟨(Real.exp (k*d)-1)/k, div_nonneg (by linarith) hk.le, ?_⟩
  have he : 1+k*((Real.exp (k*d)-1)/k)=Real.exp (k*d) := by field_simp; ring
  rw [he, Real.log_exp];field_simp

theorem bounded_ray_derivative (k x : ℝ) (hk : 0 < k) (hx : 0 ≤ x) :
    HasDerivAt (fun y : ℝ => y/(1+k*y/2)) (1/(1+k*x/2)^2) x := by
  have hh : 0 < 1+k*x/2 := by positivity
  convert (hasDerivAt_id x).div ((((hasDerivAt_id x).const_mul k).div_const 2).const_add 1) hh.ne' using 1 <;>
    first | rfl | (simp only [id_eq]; field_simp; ring)

theorem bounded_reach (k x : ℝ) (hk : 0 < k) (hx : 0 ≤ x) :
    x/(1+k*x/2) < 2/k := by
  have h : 0 < 1+k*x/2 := by positivity
  apply (div_lt_div_iff₀ h hk).2
  nlinarith

theorem bounded_reach_sharp (k d : ℝ) (hk : 0 < k) (hd : 0 ≤ d) (hlim : d < 2/k) :
    ∃ x : ℝ, 0 ≤ x ∧ x/(1+k*x/2)=d := by
  have h : 0 < 1-k*d/2 := by have := (lt_div_iff₀ hk).1 hlim; nlinarith
  let x := d/(1-k*d/2)
  have hx : 0 ≤ x := div_nonneg hd h.le
  refine ⟨x,hx,?_⟩
  apply (div_eq_iff (by positivity : (1+k*x/2) ≠ 0)).2
  have hmul : x*(1-k*d/2)=d := (div_mul_cancel₀ _ h.ne')
  nlinarith only [hmul]

theorem common_accelerating_mix (p q w : ℝ) (hp : 0 < p) (hq : 0 < q)
    (hp1 : p ≤ 1) (hq1 : q ≤ 1) (hw : 0 ≤ w) (hw1 : w ≤ 1) :
    0 < (1-w)*p+w*q ∧ (1-w)*p+w*q ≤ 1 := by
  by_cases h : w=1
  · simp [h,hq,hq1]
  · have hw' : 0 < 1-w := sub_pos.mpr (lt_of_le_of_ne hw1 h)
    constructor
    · exact add_pos_of_pos_of_nonneg (mul_pos hw' hp) (mul_nonneg hw hq.le)
    · nlinarith [mul_nonneg hw'.le (sub_nonneg.mpr hp1),mul_nonneg hw (sub_nonneg.mpr hq1)]

end
end LightReach

#print axioms LightReach.histories_match_now
#print axioms LightReach.positive_accelerations
#print axioms LightReach.first_speed_derivative
#print axioms LightReach.second_speed_derivative
#print axioms LightReach.unbounded_ray_derivative
#print axioms LightReach.unbounded_reach
#print axioms LightReach.bounded_ray_derivative
#print axioms LightReach.bounded_reach
#print axioms LightReach.bounded_reach_sharp
#print axioms LightReach.common_accelerating_mix
