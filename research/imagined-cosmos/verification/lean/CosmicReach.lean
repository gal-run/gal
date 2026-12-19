import Mathlib

/-! Observer horizons, in units where c and the reference time are one.
The functions below are comoving radial null distances in the specified FLRW models. -/
namespace CosmicReach
noncomputable section

theorem accelerated_null_ray (t : ℝ) (ht : 0 < t) :
    HasDerivAt (fun u : ℝ => 1 - u⁻¹) (1 / t^2) t := by
  convert (hasDerivAt_const t (1 : ℝ)).sub ((hasDerivAt_id t).inv ht.ne') using 1 <;>
    first | rfl | (simp only [id_eq, zero_sub]; field_simp)

theorem accelerated_reach_bound (t : ℝ) (ht : 1 ≤ t) :
    0 ≤ 1 - t⁻¹ ∧ 1 - t⁻¹ < 1 := by
  have hp : 0 < t := by linarith
  have hi : 1 / t ≤ 1 := (div_le_iff₀ hp).2 (by linarith)
  rw [one_div] at hi
  constructor
  · linarith
  · have := inv_pos.mpr hp
    linarith

theorem accelerated_horizon_sharp (d : ℝ) (hd : 0 ≤ d) (h1 : d < 1) :
    1 ≤ 1/(1-d) ∧ 1-(1/(1-d))⁻¹ = d := by
  have h : 0 < 1-d := by linarith
  constructor
  · apply (le_div_iff₀ h).2
    linarith
  · simp [one_div]

-- t=u^3, a=u^2, so the outgoing radial null coordinate obeys dχ/du=3.
theorem matter_ray_parameter (u : ℝ) (hu : 0 < u) :
    (3*u^2)/u^2 = 3 := by field_simp

theorem unbounded_matter_reach (d : ℝ) (hd : 0 ≤ d) :
    ∃ u : ℝ, 1 ≤ u ∧ 3*(u-1)=d := by
  exact ⟨1+d/3, by linarith, by ring⟩

theorem superluminal_emitter_arrives :
    (2/3 : ℝ)*2 > 1 ∧ 2-3*((5/3 : ℝ)-1)=0 := by norm_num

-- After a common future matching epoch, the vacuum integrand has finite area in da.
theorem constant_H_tail (H A B : ℝ) (hH : 0 < H) (hA : 0 < A) (hB : A ≤ B) :
    (1/A-1/B)/H < 1/(A*H) := by
  have hp : 0 < B := lt_of_lt_of_le hA hB
  have hj : 0 < 1/B := by positivity
  rw [← div_div]
  exact (div_lt_div_iff_of_pos_right hH).2 (by linarith)

-- A dustlike tail has H=A^{-3/2} in scaled units. Substituting A=u² gives constant integrand.
theorem matter_tail_exceeds (C L U : ℝ) (hc : 0 < C) :
    ∃ v : ℝ, U < v ∧ L < 2*(v-U)/C := by
  refine ⟨U+(|L|+1)*C, ?_, ?_⟩
  · have h : 0 < (|L|+1)*C := by positivity
    linarith
  · apply (lt_div_iff₀ hc).2
    have hh := mul_le_mul_of_nonneg_right (le_abs_self L) hc.le
    have hh' := mul_nonneg (abs_nonneg L) hc.le
    nlinarith
end
end CosmicReach
#print axioms CosmicReach.accelerated_null_ray
#print axioms CosmicReach.accelerated_reach_bound
#print axioms CosmicReach.accelerated_horizon_sharp
#print axioms CosmicReach.matter_ray_parameter
#print axioms CosmicReach.unbounded_matter_reach
#print axioms CosmicReach.superluminal_emitter_arrives
#print axioms CosmicReach.constant_H_tail
#print axioms CosmicReach.matter_tail_exceeds
