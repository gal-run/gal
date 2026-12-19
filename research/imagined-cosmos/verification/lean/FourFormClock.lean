import Mathlib

/-! Conditional fixed-flux identities for a local four-form sequester.
No cosmological parameter, field equation or observation is asserted as an axiom. -/
namespace FourFormClock
noncomputable section
open Real
abbrev Mixed := Matrix (Fin 4) (Fin 4) ℝ
def shifted (T : Mixed) (w : ℝ) : Mixed := T - w • (1 : Mixed)
def source (T : Mixed) (avg residual : ℝ) : Mixed := T - (avg / 4 + residual) • (1 : Mixed)

theorem shifted_trace (T : Mixed) (w : ℝ) :
    Matrix.trace (shifted T w) = Matrix.trace T - 4*w := by
  simp [shifted, Matrix.trace_smul, Matrix.trace_sub, Matrix.trace_one, mul_comm]

theorem cancellation (T : Mixed) (avg residual w : ℝ) :
    source (shifted T w) (avg - 4*w) residual = source T avg residual := by
  ext i j
  simp only [source, shifted, Matrix.sub_apply, Matrix.smul_apply, smul_eq_mul]
  ring

theorem fixed_flux_shift (s : ℝ → ℝ) (v c z d : ℝ) (hc : c ≠ 0)
    (h : v = s z * c) : v = s (z-d) * c ↔ s (z-d) = s z := by
  rw [h]
  constructor
  · intro he
    exact (mul_right_cancel₀ hc he).symm
  · intro he
    rw [he]

theorem injective_shift (s : ℝ → ℝ) (hi : Function.Injective s) (z d : ℝ)
    (h : s (z-d) = s z) : d = 0 := by have := hi h; linarith

theorem all_shift_slope (f : ℝ → ℝ) :
    (∀ z d, deriv f (z-d) = deriv f z) ↔ ∀ z, deriv f z = deriv f 0 := by
  constructor
  · intro h z
    simpa using (h z z).symm
  · intro h z d
    rw [h (z-d), h z]

theorem affine_necessary (f : ℝ → ℝ) (hf : Differentiable ℝ f)
    (hs : ∀ z d, deriv f (z-d) = deriv f z) (x : ℝ) :
    f x = f 0 + deriv f 0 * x := by
  let c := deriv f 0
  have hzero : ∀ t : ℝ, deriv (fun y : ℝ => f y - c*y) t = 0 := by
    intro t
    have h : HasDerivAt (fun y : ℝ => f y - c*y) (deriv f t - c*1) t :=
      (hf t).hasDerivAt.sub ((hasDerivAt_id t).const_mul c)
    rw [h.deriv, (all_shift_slope f).mp hs t]
    simp [c]
  have hd : Differentiable ℝ (fun y : ℝ => f y - c*y) := by fun_prop
  have h := is_const_of_deriv_eq_zero hd hzero x 0
  dsimp [c] at h
  linarith

theorem affine_sufficient (a b z d : ℝ) :
    deriv (fun y : ℝ => a+b*y) (z-d) = deriv (fun y : ℝ => a+b*y) z := by
  simp

theorem shift_compensation (w l w' l' : ℝ) (h : w' + l' = w+l) :
    l' = l-(w'-w) := by linarith

theorem curvature_from_period (A X V m g : ℝ)
    (hA : V*X^2=A) (hJ : 3*X*V=π*m*g) :
    π*m*g*X=3*A := by rw [← hJ, ← hA];ring

theorem period_compatibility (A X V n m g₁ g₂ s : ℝ)
    (hA : V*X^2=A) (hJ : 3*X*V=π*m*g₂) (hV : s*V=2*π*n*g₁) :
    18*A*n*g₁ = π*m^2*g₂^2*s := by
  have ht : π * (18*A*n*g₁) = π * (π*m^2*g₂^2*s) := calc
    _ = 9*A*(2*π*n*g₁) := by ring
    _ = (3*X*V)^2*s := by rw [← hV, ← hA];ring
    _ = _ := by rw [hJ];ring
  exact mul_left_cancel₀ Real.pi_ne_zero ht

theorem no_integer_period (a b : ℤ) (hb : b ≠ 0) : π*(b:ℝ) ≠ (a:ℝ) := by
  intro he
  exact ((irrational_iff_ne_rational π).mp irrational_pi a b hb) ((eq_div_iff (by exact_mod_cast hb)).mpr he)

theorem sphere_unit_obstruction (n m : ℤ) (hn : 0<n) :
    48*π*(n:ℝ) ≠ (m:ℝ)^2 := by
  intro h
  apply no_integer_period (m^2) (48*n) (by positivity)
  push_cast
  linarith

theorem surface_unit_obstruction (d n m : ℤ) (hd : 0<d) (hn : 0<n) :
    4*π*(d:ℝ)*(n:ℝ) ≠ (m:ℝ)^2 := by
  intro h
  apply no_integer_period (m^2) (4*d*n) (by positivity)
  push_cast
  linear_combination h

theorem sphere_matched_family (m : ℝ) : 48*π*(m^2)*(1/(48*π)) = m^2 := by
  field_simp [Real.pi_ne_zero]

theorem rescaling (s e k : ℝ) (hk : k ≠ 0) : (s/k)/(e/k) = s/e := by
  by_cases he : e=0
  · simp [he]
  · field_simp

theorem same_winding_same_shape (k a b : ℝ) (hk : 0 < k) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (h : k * a^2 = k * b^2) : a = b := by
  have hs := mul_left_cancel₀ (ne_of_gt hk) h
  have hp : (a - b) * (a + b) = 0 := by nlinarith only [hs]
  rcases mul_eq_zero.mp hp with h₁ | h₂ <;> linarith

def phase (t : ℝ) : ℂ := Complex.exp ((t:ℂ)*(2*Real.pi*Complex.I))

theorem phase_one (t : ℝ) : phase t = 1 ↔ ∃ n : ℤ, t=(n:ℝ) := by
  rw [phase, Complex.exp_eq_one_iff]
  constructor
  · rintro ⟨n, hn⟩
    have ht := mul_right_cancel₀ Complex.two_pi_I_ne_zero hn
    exact ⟨n, by exact_mod_cast ht⟩
  · rintro ⟨n, rfl⟩
    exact ⟨n, by norm_cast⟩

theorem phases_equal (x y : ℝ) : phase x=phase y ↔ ∃ n : ℤ, x-y=(n:ℝ) := by
  change Complex.exp _ = Complex.exp _ ↔ _
  rw [Complex.exp_eq_exp_iff_exp_sub_eq_one, ← sub_mul]
  simpa only [phase, Complex.ofReal_sub] using phase_one (x-y)

theorem three_windings (t : ℝ) :
    (phase (4*t)=phase t ∧ phase (9*t)=phase t) ↔ ∃ n : ℤ, t=(n:ℝ) := by
  rw [phases_equal, phases_equal]
  constructor
  · rintro ⟨⟨u, hu⟩,⟨v, hv⟩⟩
    refine ⟨3*u-v, ?_⟩
    push_cast
    linarith
  · rintro ⟨n, rfl⟩
    constructor
    · exact ⟨3*n, by push_cast;ring⟩
    · exact ⟨8*n, by push_cast;ring⟩

theorem midpoint_residual (h : ℝ) (k : ℤ) (hh : 0<h) :
    h/2 ≤ |h/2-h*(k:ℝ)| := by
  rcases le_or_gt k 0 with hk | hk
  · have hkr : (k:ℝ) ≤ 0 := by exact_mod_cast hk
    rw [abs_of_nonneg (by nlinarith [mul_nonpos_of_nonneg_of_nonpos hh.le hkr])]
    nlinarith [mul_nonpos_of_nonneg_of_nonpos hh.le hkr]
  · have hk1 : (1:ℝ) ≤ (k:ℝ) := by exact_mod_cast (show 1 ≤ k by omega)
    rw [abs_of_nonpos (by nlinarith [mul_le_mul_of_nonneg_left hk1 hh.le])]
    nlinarith [mul_le_mul_of_nonneg_left hk1 hh.le]

theorem curvature_tides (l : ℝ) (hl : l ≠ 0) :
    l+0+0=l/3+l/3+l/3 ∧ l≠l/3 := by
  constructor
  · ring
  · intro h
    exact hl (by linarith)

theorem intercept_free (x y b : ℝ) : (x+b)-(y+b)=x-y := by ring
theorem covered_rejection (obs lower predicted se k : ℝ)
    (hl : lower ≤ predicted) (hs : obs+k*se<lower) : obs+k*se<predicted := lt_of_lt_of_le hs hl


/-- Both period equations on one closed Einstein four-manifold, in reduced Planck units. -/
theorem round_joint_impossible (n m : ℤ) (hn : 0 < n) (X V : ℝ)
    (ha : V*X^2 = 8*π^2/3) (hj : 3*X*V=π*(m:ℝ)) (hv : V=2*π*(n:ℝ)) : False := by
  have hc := period_compatibility _ X V (n:ℝ) (m:ℝ) 1 1 1 ha (by simpa using hj) (by simpa using hv)
  apply sphere_unit_obstruction n m hn
  apply mul_left_cancel₀ Real.pi_ne_zero
  linear_combination hc

theorem surface_joint_impossible (d n m : ℤ) (hd : 0 < d) (hn : 0 < n) (X V : ℝ)
    (ha : V*X^2 = 2*π^2*(d:ℝ)/9) (hj : 3*X*V=π*(m:ℝ)) (hv : V=2*π*(n:ℝ)) : False := by
  have hc := period_compatibility _ X V (n:ℝ) (m:ℝ) 1 1 1 ha (by simpa using hj) (by simpa using hv)
  apply surface_unit_obstruction d n m hd hn
  apply mul_left_cancel₀ Real.pi_ne_zero
  linear_combination hc

/-- Round geometry admits every strictly positive gravitational winding with this fixed
slope/charge ratio. The second integration constant then scales quadratically. -/
theorem round_family_exists (m : ℝ) (hm : 0 < m) :
    ∃ X V : ℝ, 0 < X ∧ 0 < V ∧ V*X^2=8*π^2/3 ∧ 3*X*V=π*m ∧ V=2*π*m^2*(1/(48*π)) := by
  refine ⟨8*π/m, m^2/24, by positivity, by positivity, ?_, ?_, ?_⟩
  all_goals (field_simp [hm.ne', Real.pi_ne_zero]; ring)

theorem flux_lattice_approximates (h x : ℝ) (hh : 0 < h) :
    ∃ k : ℤ, |x - h*(k:ℝ)| ≤ h/2 := by
  let y := x/h + 1/2
  let k := ⌊y⌋
  have h₁ : (k:ℝ) ≤ y := Int.floor_le _
  have h₂ : y < (k:ℝ)+1 := Int.lt_floor_add_one _
  have r₁ := mul_le_mul_of_nonneg_right h₁ hh.le
  have r₂ := mul_lt_mul_of_pos_right h₂ hh
  have hcancel : x/h*h=x := div_mul_cancel₀ x hh.ne'
  dsimp [y] at r₁ r₂
  refine ⟨k, abs_le.mpr ⟨?_, ?_⟩⟩ <;> nlinarith only [r₁,r₂,hcancel]

theorem finite_history_trace (K V J T L : ℝ) (hV : V ≠ 0)
    (h : K*J=4*L*V-T) : K*(J/V)=4*L-T/V := by
  field_simp [hV];linarith

#print axioms round_joint_impossible
#print axioms surface_joint_impossible
#print axioms round_family_exists
#print axioms flux_lattice_approximates
#print axioms finite_history_trace

#print axioms shifted_trace
#print axioms cancellation
#print axioms fixed_flux_shift
#print axioms injective_shift
#print axioms all_shift_slope
#print axioms affine_necessary
#print axioms affine_sufficient
#print axioms shift_compensation
#print axioms curvature_from_period
#print axioms period_compatibility
#print axioms no_integer_period
#print axioms sphere_unit_obstruction
#print axioms surface_unit_obstruction
#print axioms sphere_matched_family
#print axioms rescaling
#print axioms same_winding_same_shape
#print axioms phase_one
#print axioms phases_equal
#print axioms three_windings
#print axioms midpoint_residual
#print axioms curvature_tides
#print axioms intercept_free
#print axioms covered_rejection
end
end FourFormClock
