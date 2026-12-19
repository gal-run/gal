import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
import Mathlib.Tactic

/-! Exact statements behind the test of Lombriser's prediction `Ω_Λ = 0.704` (arXiv:1901.08588).
The letter varies the Einstein–Hilbert action also with respect to the Planck mass squared, which
gives the constraint `∫ √−g (R − 2 lam) = 0` (its eq. 3). Throughout `m = 1/M²`, `u = 1/a`,
`v = ȧ`, and `C = ρ_m a³/(3M²)`, `Cr = ρ_r a⁴/(3M²)` are the constants of dust and radiation. -/
noncomputable section
open MeasureTheory
open scoped Interval

namespace PlanckMassVariation

/-- (a) Any perfect fluid. With the Friedmann equations of the letter's eq. 2, `H2 = (ȧ/a)²` and
`q = ä/a`, the Ricci scalar `6(q + H2 + k u²)` minus `2 lam` is `2 lam + (ρ − 3p)/M²`. -/
theorem ricci_minus_two_lambda_fluid (H2 q k u m rho p lam : ℝ)
    (hF : H2 = m*rho/3 - k*u^2 + lam/3) (hA : q = -m*(rho + 3*p)/6 + lam/3) :
    6*(q + H2 + k*u^2) - 2*lam = 2*lam + m*(rho - 3*p) := by
  rw [hF, hA]
  ring

/-- (a) Dust `rm` and radiation `rr` (pressure `rr/3`): `R − 2 lam = 2 lam + ρ_m/M²`. -/
theorem ricci_minus_two_lambda (H2 q k u m rm rr lam : ℝ)
    (hF : H2 = m*(rm + rr)/3 - k*u^2 + lam/3)
    (hA : q = -m*((rm + rr) + 3*(rr/3))/6 + lam/3) :
    6*(q + H2 + k*u^2) - 2*lam = 2*lam + m*rm := by
  rw [hF, hA]
  ring

/-- (a) The same in any geometry, from the trace of eq. 2, `−R + 4 lam = T/M²`. -/
theorem trace_form (R lam m T : ℝ) (h : -R + 4*lam = m*T) : R - 2*lam = 2*lam - m*T := by
  linarith

/-- (b) The constraint integral of a homogeneous region over a time interval is linear in
`lam`: `∫ (2 lam + ρ/M²) a³ = 2 lam ∫ a³ + (1/M²) ∫ ρ a³`. -/
theorem constraint_integral (a rho : ℝ → ℝ) (t1 t2 lam m : ℝ) (ha : Continuous a)
    (hr : Continuous rho) :
    (∫ t in t1..t2, (2*lam*(a t)^3 + m*(rho t*(a t)^3)))
      = 2*lam*(∫ t in t1..t2, (a t)^3) + m*(∫ t in t1..t2, rho t*(a t)^3) := by
  have h1 : Continuous (fun t => (a t)^3) := ha.pow 3
  have h2 : Continuous (fun t => rho t*(a t)^3) := hr.mul h1
  have hA : IntervalIntegrable (fun t => 2*lam*(a t)^3) volume t1 t2 :=
    (continuous_const.mul h1).intervalIntegrable t1 t2
  have hB : IntervalIntegrable (fun t => m*(rho t*(a t)^3)) volume t1 t2 :=
    (continuous_const.mul h2).intervalIntegrable t1 t2
  have e1 : (∫ t in t1..t2, (2*lam*(a t)^3 + m*(rho t*(a t)^3)))
      = (∫ t in t1..t2, 2*lam*(a t)^3) + ∫ t in t1..t2, m*(rho t*(a t)^3) :=
    intervalIntegral.integral_add hA hB
  have e2 : (∫ t in t1..t2, 2*lam*(a t)^3) = 2*lam*(∫ t in t1..t2, (a t)^3) :=
    intervalIntegral.integral_const_mul (2*lam) (fun t => (a t)^3)
  have e3 : (∫ t in t1..t2, m*(rho t*(a t)^3)) = m*(∫ t in t1..t2, rho t*(a t)^3) :=
    intervalIntegral.integral_const_mul m (fun t => rho t*(a t)^3)
  rw [e1, e2, e3]

/-- (b) With positive four-volume `V = ∫ a³` and positive `Mm = ∫ ρ_m a³`, the constraint fixes
`lam = −⟨ρ_m⟩/(2M²)`, which is negative. -/
theorem constraint_forces_negative (lam m V Mm : ℝ) (hm : 0 < m) (hV : 0 < V) (hMm : 0 < Mm)
    (h : 2*lam*V + m*Mm = 0) : lam = -(m*(Mm/V))/2 ∧ lam < 0 := by
  have hV' : V ≠ 0 := hV.ne'
  have hpos : 0 < m*Mm := mul_pos hm hMm
  have h1 : lam*V = -(m*Mm)/2 := by linarith
  have h2 : lam = -(m*Mm)/2/V := eq_div_of_mul_eq hV' h1
  have h3 : -(m*Mm)/2/V = -(m*(Mm/V))/2 := by ring
  have hneg : lam < 0 := by
    by_contra hcon
    have h4 : 0 ≤ lam*V := mul_nonneg (not_lt.mp hcon) hV.le
    linarith
  exact ⟨h2.trans h3, hneg⟩

/-- (b) No `lam ≥ 0` satisfies the constraint. -/
theorem no_nonnegative_lambda (lam m V Mm : ℝ) (hm : 0 < m) (hV : 0 < V) (hMm : 0 < Mm)
    (hl : 0 ≤ lam) : 0 < 2*lam*V + m*Mm := by
  have h1 : 0 ≤ lam*V := mul_nonneg hl hV.le
  have h2 : 0 < m*Mm := mul_pos hm hMm
  linarith

/-- (c) `(a² ȧ)' = 3C/2 + Cr/a − 2 k a + lam a³`. -/
theorem volume_momentum_derivative (a v : ℝ → ℝ) (t acc C Cr k lam u : ℝ) (hu : u * a t = 1)
    (ha : HasDerivAt a (v t) t) (hv : HasDerivAt v acc t)
    (hF : (v t)^2 = C*u + Cr*u^2 - k + lam*(a t)^2/3)
    (hA : acc = -C*u^2/2 - Cr*u^3 + lam*(a t)/3) :
    HasDerivAt (fun s => a s * a s * v s)
      (3*C/2 + Cr*u - 2*k*(a t) + lam*(a t * a t * a t)) t := by
  have h3 : HasDerivAt (fun s => a s * a s * v s)
      ((v t * a t + a t * v t) * v t + a t * a t * acc) t := (ha.mul ha).mul hv
  have e : 3*C/2 + Cr*u - 2*k*(a t) + lam*(a t * a t * a t)
      = (v t * a t + a t * v t) * v t + a t * a t * acc := by
    linear_combination ((C/2)*(u*a t - 3) + Cr*u*(u*a t - 1)) * hu + (-2*a t) * hF
      + (-(a t * a t)) * hA
  rw [e]
  exact h3

/-- (d) Integrated over an interval on which the solution is regular:
`∫ (2 lam a³ + 3C + 2 Cr/a − 4 k a) dt = 2 [a² ȧ]`. -/
theorem constraint_boundary (a v acc u : ℝ → ℝ) (t1 t2 C Cr k lam : ℝ)
    (hu : ∀ t ∈ Set.uIcc t1 t2, u t * a t = 1)
    (ha : ∀ t ∈ Set.uIcc t1 t2, HasDerivAt a (v t) t)
    (hv : ∀ t ∈ Set.uIcc t1 t2, HasDerivAt v (acc t) t)
    (hF : ∀ t ∈ Set.uIcc t1 t2, (v t)^2 = C*u t + Cr*(u t)^2 - k + lam*(a t)^2/3)
    (hA : ∀ t ∈ Set.uIcc t1 t2, acc t = -C*(u t)^2/2 - Cr*(u t)^3 + lam*(a t)/3)
    (hint : IntervalIntegrable
      (fun t => 2*lam*(a t * a t * a t) + 3*C + 2*Cr*u t - 4*k*a t) volume t1 t2) :
    (∫ t in t1..t2, (2*lam*(a t * a t * a t) + 3*C + 2*Cr*u t - 4*k*a t))
      = 2*(a t2 * a t2 * v t2) - 2*(a t1 * a t1 * v t1) := by
  have hd : ∀ t ∈ Set.uIcc t1 t2, HasDerivAt (fun s => 2*(a s * a s * v s))
      (2*lam*(a t * a t * a t) + 3*C + 2*Cr*u t - 4*k*a t) t := by
    intro t ht
    have h : HasDerivAt (fun s => 2*(a s * a s * v s))
        (2*(3*C/2 + Cr*u t - 2*k*(a t) + lam*(a t * a t * a t))) t :=
      (volume_momentum_derivative a v t (acc t) C Cr k lam (u t) (hu t ht) (ha t ht) (hv t ht)
        (hF t ht) (hA t ht)).const_mul 2
    have e : 2*lam*(a t * a t * a t) + 3*C + 2*Cr*u t - 4*k*a t
        = 2*(3*C/2 + Cr*u t - 2*k*(a t) + lam*(a t * a t * a t)) := by ring
    rw [e]
    exact h
  exact intervalIntegral.integral_eq_sub_of_hasDerivAt hd hint

/-- (d) Hence the constraint integral `∫ (2 lam a³ + 3C)` is the boundary term `B = 2[a² ȧ]`
minus `2 Cr ∫ dt/a` plus `4 k ∫ a dt`. -/
theorem constraint_split (a u : ℝ → ℝ) (t1 t2 C Cr k lam B : ℝ)
    (h1 : IntervalIntegrable (fun t => 2*lam*(a t * a t * a t) + 3*C) volume t1 t2)
    (h2 : IntervalIntegrable u volume t1 t2) (h3 : IntervalIntegrable a volume t1 t2)
    (hB : (∫ t in t1..t2, (2*lam*(a t * a t * a t) + 3*C + 2*Cr*u t - 4*k*a t)) = B) :
    (∫ t in t1..t2, (2*lam*(a t * a t * a t) + 3*C))
      = B - 2*Cr*(∫ t in t1..t2, u t) + 4*k*(∫ t in t1..t2, a t) := by
  have hU : IntervalIntegrable (fun t => 2*Cr*u t) volume t1 t2 := h2.const_mul (2*Cr)
  have hW : IntervalIntegrable (fun t => 4*k*a t) volume t1 t2 := h3.const_mul (4*k)
  have e1 : (∫ t in t1..t2, (2*lam*(a t * a t * a t) + 3*C + 2*Cr*u t - 4*k*a t))
      = (∫ t in t1..t2, (2*lam*(a t * a t * a t) + 3*C + 2*Cr*u t)) - ∫ t in t1..t2, 4*k*a t :=
    intervalIntegral.integral_sub (h1.add hU) hW
  have e2 : (∫ t in t1..t2, (2*lam*(a t * a t * a t) + 3*C + 2*Cr*u t))
      = (∫ t in t1..t2, (2*lam*(a t * a t * a t) + 3*C)) + ∫ t in t1..t2, 2*Cr*u t :=
    intervalIntegral.integral_add h1 hU
  have e3 : (∫ t in t1..t2, 2*Cr*u t) = 2*Cr*(∫ t in t1..t2, u t) :=
    intervalIntegral.integral_const_mul (2*Cr) u
  have e4 : (∫ t in t1..t2, 4*k*a t) = 4*k*(∫ t in t1..t2, a t) :=
    intervalIntegral.integral_const_mul (4*k) a
  linear_combination hB - e1 - e2 - e3 + e4

/-- (d) Over a whole history, from `a = 0` to `a = 0`, the boundary term vanishes and the
constraint integral is `I = −2 Cr Q + 4 k W` with `Q = ∫ dt/a`, `W = ∫ a dt`: the constraint
holds exactly when `Cr Q = 2 k W`. -/
theorem constraint_iff (I Cr Q k W : ℝ) (h : I = -2*Cr*Q + 4*k*W) : I = 0 ↔ Cr*Q = 2*k*W := by
  constructor <;> intro h1 <;> linarith

/-- (d) Dust alone: exactly when the universe is spatially flat. -/
theorem dust_constraint_iff_flat (I k W : ℝ) (hW : 0 < W) (h : I = 4*k*W) : I = 0 ↔ k = 0 := by
  constructor
  · intro hI
    have h1 : k*W = 0 := by linarith
    rcases mul_eq_zero.mp h1 with h2 | h2
    · exact h2
    · exact absurd h2 hW.ne'
  · intro hk
    rw [h, hk]
    ring

/-- (e) Flat dust with `lam = −L`: `y = a^(3/2) = A sin (w t)`. -/
theorem flat_solution_derivative (A w t : ℝ) :
    HasDerivAt (fun s => A * Real.sin (w * s)) (A * (Real.cos (w * t) * w)) t := by
  have h := (((hasDerivAt_id' t).const_mul w).sin).const_mul A
  simpa using h

/-- (e) With `L A² = 3C` and `w² = 3L/4` it solves the Friedmann equation of flat dust,
`y'² = (9/4) C − (3/4) L y²`, for every `L`. -/
theorem flat_solution_friedmann (C L A w c s : ℝ) (hcs : c^2 + s^2 = 1) (hA : L*A^2 = 3*C)
    (hw : w^2 = 3*L/4) : (A*(c*w))^2 = 9/4*C - 3/4*L*(A*s)^2 := by
  linear_combination (3/4*L*A^2) * hcs + (3/4 : ℝ) * hA + (A^2*c^2) * hw

def sinSqPrimitive (y : ℝ) : ℝ := (y - Real.sin y * Real.cos y)/2

theorem sinSqPrimitive_derivative (x : ℝ) : HasDerivAt sinSqPrimitive (Real.sin x ^ 2) x := by
  have h : HasDerivAt (fun y => (y - Real.sin y * Real.cos y)/2)
      ((1 - (Real.cos x * Real.cos x + Real.sin x * -Real.sin x))/2) x :=
    ((hasDerivAt_id' x).sub ((Real.hasDerivAt_sin x).mul (Real.hasDerivAt_cos x))).div_const 2
  have e : Real.sin x ^ 2 = (1 - (Real.cos x * Real.cos x + Real.sin x * -Real.sin x))/2 := by
    linear_combination (1/2 : ℝ) * Real.sin_sq_add_cos_sq x
  rw [e]
  exact h

/-- (e) Over one cycle, in the phase `x = w t`, `∫₀^π sin² = π/2`. -/
theorem sin_sq_integral : (∫ x in (0:ℝ)..Real.pi, Real.sin x ^ 2) = Real.pi/2 := by
  have hc : Continuous (fun x : ℝ => Real.sin x ^ 2) := Real.continuous_sin.pow 2
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun x _ => sinSqPrimitive_derivative x)
    (hc.intervalIntegrable 0 Real.pi)]
  unfold sinSqPrimitive
  rw [Real.sin_pi, Real.sin_zero]
  ring

/-- (e) So the mean of `a³ = A² sin²` over the cycle is `A²/2`. -/
theorem cycle_mean : (∫ x in (0:ℝ)..Real.pi, Real.sin x ^ 2)/Real.pi = 1/2 := by
  rw [sin_sq_integral, div_eq_iff Real.pi_ne_zero]
  ring

/-- (e) The mean density, `3M² C/(A²/2)`, is twice the density at the turn, `3M² C/A²`. -/
theorem mean_density_twice_turn (C A : ℝ) : C/(A^2*(1/2)) = 2*(C/A^2) := by
  ring

/-- (e) Per unit time the constraint reads `2 lam ⟨a³⟩ + 3C` with `lam = −L` and
`⟨a³⟩ = A²/2`: it holds for every `L`. -/
theorem flat_constraint_holds (C L A : ℝ) (hA : L*A^2 = 3*C) : 2*(-L)*(A^2*(1/2)) + 3*C = 0 := by
  linear_combination (-1 : ℝ) * hA

/-- (f) The cell `ḃ² = 1/b − kap + b²` (`ub = 1/b`) has acceleration `b − ub²/2`. At rest with
no acceleration, `b³ = 1/2` and `kap = 3 b²`. -/
theorem critical_cell (b ub kap : ℝ) (hub : ub * b = 1) (hrest : ub - kap + b^2 = 0)
    (hacc : b - ub^2/2 = 0) : b^3 = 1/2 ∧ kap = 3*b^2 := by
  have h1 : b^3 = 1/2 := by
    linear_combination (b^2) * hacc + (1/2*(ub*b + 1)) * hub
  refine ⟨h1, ?_⟩
  linear_combination (-1 : ℝ) * hrest + (-2*ub) * h1 + (2*b^2) * hub

/-- (f) There the cell's density is `2 M² lam` (`ρ/M² = lam/b³`): the letter's rule
`⟨τ⟩/(2M²)` with `τ = +ρ` returns `lam`, and the rule of (b) returns `−lam`. -/
theorem critical_cell_leftover (lam m rho b ub : ℝ) (hub : ub * b = 1) (hb : b^3 = 1/2)
    (hrho : m*rho = lam*ub^3) : m*rho/2 = lam ∧ -(m*rho)/2 = -lam := by
  have h : ub^3 = 2 := by
    linear_combination (2*((ub*b)^2 + ub*b + 1)) * hub - (2*ub^3) * hb
  constructor
  · linear_combination (1/2 : ℝ) * hrho + (lam/2) * h
  · linear_combination (-1/2 : ℝ) * hrho - (lam/2) * h

/-- (g) At the turn of a cell that collapses the acceleration `b − ub²/2` is negative, so the
turn lies below the static radius: `b³ < 1/2`. -/
theorem turn_below_static (b ub : ℝ) (hb : 0 < b) (hub : ub * b = 1) (hacc : b - ub^2/2 < 0) :
    b^3 < 1/2 := by
  have h : b^3 - 1/2 = b^2*(b - ub^2/2) := by
    linear_combination (1/2*(ub*b + 1)) * hub
  have h2 : b^2*(b - ub^2/2) < 0 := mul_neg_of_pos_of_neg (pow_pos hb 2) hacc
  linarith

/-- (g) A cell that stays below the static radius, `b³ ≤ c < 1/2`, has `∫ b³ < T/2`. -/
theorem collapsing_cell_mean (b : ℝ → ℝ) (T c : ℝ) (hT : 0 < T) (hc : c < 1/2)
    (hb : Continuous b) (hle : ∀ t ∈ Set.Icc 0 T, (b t)^3 ≤ c) :
    (∫ t in (0:ℝ)..T, (b t)^3) < T/2 := by
  have h1 : (∫ t in (0:ℝ)..T, (b t)^3) ≤ ∫ _ in (0:ℝ)..T, c :=
    intervalIntegral.integral_mono_on hT.le ((hb.pow 3).intervalIntegrable 0 T)
      (continuous_const.intervalIntegrable 0 T) hle
  have h2 : (∫ _ in (0:ℝ)..T, c) = T*c := by
    rw [intervalIntegral.integral_const, smul_eq_mul, sub_zero]
  have h3 : T*c < T*(1/2) := mul_lt_mul_of_pos_left hc hT
  linarith

/-- (g) Its mean density in units of `M² lam`, `T/∫ b³`, therefore exceeds 2 (the letter's
eq. 15). -/
theorem collapsing_cell_ratio (T I : ℝ) (hI : 0 < I) (h : I < T/2) : 2 < T/I := by
  have hI' : I ≠ 0 := hI.ne'
  by_contra hcon
  have h3 : T/I ≤ 2 := not_lt.mp hcon
  have h4 : T/I*I ≤ 2*I := mul_le_mul_of_nonneg_right h3 hI.le
  have h5 : T/I*I = T := by
    field_simp
  linarith

def sinhSqPrimitive (y : ℝ) : ℝ := (Real.sinh y * Real.cosh y - y)/2

theorem sinhSqPrimitive_derivative (x : ℝ) :
    HasDerivAt sinhSqPrimitive (Real.sinh x ^ 2) x := by
  have h : HasDerivAt (fun y => (Real.sinh y * Real.cosh y - y)/2)
      ((Real.cosh x * Real.cosh x + Real.sinh x * Real.sinh x - 1)/2) x :=
    (((Real.hasDerivAt_sinh x).mul (Real.hasDerivAt_cosh x)).sub (hasDerivAt_id' x)).div_const 2
  have e : Real.sinh x ^ 2
      = (Real.cosh x * Real.cosh x + Real.sinh x * Real.sinh x - 1)/2 := by
    linear_combination (-1/2 : ℝ) * Real.cosh_sq x
  rw [e]
  exact h

/-- (h) The background `a³ ∝ sinh² x`: `∫₀ˣ sinh² = (sinh x cosh x − x)/2`. -/
theorem sinh_sq_integral (x : ℝ) :
    (∫ y in (0:ℝ)..x, Real.sinh y ^ 2) = (Real.sinh x * Real.cosh x - x)/2 := by
  have hc : Continuous (fun y : ℝ => Real.sinh y ^ 2) := Real.continuous_sinh.pow 2
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun y _ => sinhSqPrimitive_derivative y)
    (hc.intervalIntegrable 0 x)]
  unfold sinhSqPrimitive
  rw [Real.sinh_zero]
  ring

/-- (h) In terms of `S = sinh 2x`: `4 ∫₀ˣ sinh² = S − 2x`. -/
theorem sinh_sq_integral_two_mul (x : ℝ) :
    4*(∫ y in (0:ℝ)..x, Real.sinh y ^ 2) = Real.sinh (2*x) - 2*x := by
  rw [sinh_sq_integral, Real.sinh_two_mul]
  ring

/-- (h) The letter's rule: the mean density up to `x`, `M² lam x/I` with `I = ∫₀ˣ sinh²`, over
`2 M² lam` is one exactly when `sinh 2x = 4x`. -/
theorem letter_collapse_condition (x I S : ℝ) (hI : 0 < I) (hint : 4*I = S - 2*x) :
    x/I/2 = 1 ↔ S = 4*x := by
  have hI' : I ≠ 0 := hI.ne'
  rw [div_div, div_eq_one_iff_eq (mul_ne_zero hI' two_ne_zero)]
  constructor <;> intro h <;> linarith

/-- (h) The precursor's rule, over `4 M² lam`: exactly when `sinh 2x = 3x`. -/
theorem precursor_collapse_condition (x I S : ℝ) (hI : 0 < I) (hint : 4*I = S - 2*x) :
    x/I/4 = 1 ↔ S = 3*x := by
  have hI' : I ≠ 0 := hI.ne'
  have h4 : (4:ℝ) ≠ 0 := by norm_num
  rw [div_div, div_eq_one_iff_eq (mul_ne_zero hI' h4)]
  constructor <;> intro h <;> linarith

/-- (i) The letter's eq. 8. A vacuum term scaling as `M^(2 al)` adds `lv` to `lam` in the field
equations and `2 al lv` to the constraint; with the trace `⟨R⟩ = 4(lam + lv) − ⟨τ⟩/M²` the total
constant is `[(1 − al) lam + ⟨τ⟩/(2M²)]/(2 − al)`. -/
theorem general_scaling (R lam lv al mtau : ℝ) (hc : R - 2*lam - 2*al*lv = 0)
    (ht : R = 4*(lam + lv) - mtau) : (2 - al)*(lam + lv) = (1 - al)*lam + mtau/2 := by
  linear_combination (1/2 : ℝ) * hc - (1/2 : ℝ) * ht

end PlanckMassVariation
