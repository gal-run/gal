import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
import Mathlib.Analysis.Calculus.LocalExtr.Rolle
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic

/-! Exact statements behind the test of Gaztañaga's boundary rule `Λ = 4πG⟨ρ + 3p⟩`
(MNRAS 494, 2766 and MNRAS 502, 436). Throughout `a` is the scale factor, `v = ȧ`, `acc = ä`,
`k = 8πG`, and `y = a^(3/2)`. For matter and a positive constant the flat solution is
`y = A sinh (w t)` with `w² = 3 lam/4`, so that `a³ = A² sinh²` and `ρ_m/ρ_Λ = 1/sinh²`. -/
noncomputable section
open MeasureTheory
open scoped Interval

namespace ZeroActionBoundary

/-- (a) For any expansion history, `(a² ȧ)' = a² ä + 2 a ȧ²`. -/
theorem expansion_flux_split (a v : ℝ → ℝ) (t acc : ℝ) (ha : HasDerivAt a (v t) t)
    (hv : HasDerivAt v acc t) :
    HasDerivAt (fun s => a s * a s * v s) (a t * a t * acc + 2 * a t * (v t)^2) t := by
  have h3 : HasDerivAt (fun s => a s * a s * v s)
      ((v t * a t + a t * v t) * v t + a t * a t * acc) t := (ha.mul ha).mul hv
  have e : a t * a t * acc + 2 * a t * (v t)^2
      = (v t * a t + a t * v t) * v t + a t * a t * acc := by ring
  rw [e]
  exact h3

/-- (a) Integrated over an interval: `∫ a² ä = [a² ȧ] − ∫ 2 a ȧ²`. The integral of `R⁰₀` over the
history of a comoving region is the flux of the expansion through its two time slices plus a
bulk term of fixed sign. -/
theorem ricci_integral_split (a v acc : ℝ → ℝ) (t1 t2 : ℝ)
    (ha : ∀ t ∈ Set.uIcc t1 t2, HasDerivAt a (v t) t)
    (hv : ∀ t ∈ Set.uIcc t1 t2, HasDerivAt v (acc t) t)
    (h1 : IntervalIntegrable (fun t => a t * a t * acc t) volume t1 t2)
    (h2 : IntervalIntegrable (fun t => 2 * a t * (v t)^2) volume t1 t2) :
    (∫ t in t1..t2, a t * a t * acc t)
      = (a t2 * a t2 * v t2 - a t1 * a t1 * v t1) - ∫ t in t1..t2, 2 * a t * (v t)^2 := by
  have hd : ∀ t ∈ Set.uIcc t1 t2, HasDerivAt (fun s => a s * a s * v s)
      (a t * a t * acc t + 2 * a t * (v t)^2) t := fun t ht =>
    expansion_flux_split a v t (acc t) (ha t ht) (hv t ht)
  have hsum : IntervalIntegrable (fun t => a t * a t * acc t + 2 * a t * (v t)^2) volume t1 t2 :=
    h1.add h2
  have e1 : (∫ t in t1..t2, (a t * a t * acc t + 2 * a t * (v t)^2))
      = a t2 * a t2 * v t2 - a t1 * a t1 * v t1 :=
    intervalIntegral.integral_eq_sub_of_hasDerivAt hd hsum
  have e2 : (∫ t in t1..t2, (a t * a t * acc t + 2 * a t * (v t)^2))
      = (∫ t in t1..t2, a t * a t * acc t) + ∫ t in t1..t2, 2 * a t * (v t)^2 :=
    intervalIntegral.integral_add h1 h2
  linarith

/-- (a) Matter era, `a = c²` with `c³ = t`, so `ȧ = (2/3)/c` and `ä = −(2/9)/c⁴`: the integrand
`a² ä` is `−2/9`, the bulk term `2 a ȧ²` is `8/9`, and the flux `a² ȧ` is `(2/3) t`. -/
theorem matter_era_terms (c : ℝ) (hc : c ≠ 0) :
    (c^2)^2 * (-(2/9)/c^4) = -(2/9) ∧ 2 * c^2 * ((2/3)/c)^2 = 8/9
      ∧ (c^2)^2 * ((2/3)/c) = (2/3) * c^3 := by
  have h4 : c^4 ≠ 0 := pow_ne_zero 4 hc
  refine ⟨?_, ?_, ?_⟩
  · have e : (c^2)^2 * (-(2/9)/c^4) = -(2/9) * (c^4 / c^4) := by ring
    rw [e, div_self h4, mul_one]
  · have e : 2 * c^2 * ((2/3)/c)^2 = 8/9 * (c^2 / c^2) := by ring
    rw [e, div_self (pow_ne_zero 2 hc), mul_one]
  · have e : (c^2)^2 * ((2/3)/c) = (2/3) * c^3 * (c / c) := by ring
    rw [e, div_self hc, mul_one]

/-- (a) G21's eq. 13 as an identity. The acceleration field of the expansion is `(ä/a) r` at proper
distance `r`, so at the wall `r = a X` of a comoving ball it is `acc * X`. Its flux through the wall, of
area `4π (a X)²`, is the comoving volume `(4/3) π X³` times `3 a² ä`: the wall term is the whole
integral of `R⁰₀` over the ball. -/
theorem wall_flux (a acc X : ℝ) :
    4 * Real.pi * (a * X)^2 * (acc * X) = 4/3 * Real.pi * X^3 * (3 * a^2 * acc) := by
  ring

/-- (b) Matter and a positive constant: `y = a^(3/2) = A sinh (w t)`. -/
theorem flat_solution_derivative (A w t : ℝ) :
    HasDerivAt (fun s => A * Real.sinh (w * s)) (A * (Real.cosh (w * t) * w)) t := by
  have h := (((hasDerivAt_id' t).const_mul w).sinh).const_mul A
  simpa using h

/-- (b) Its Friedmann equation, `ẏ² = w² (y² + A²)`: with `w² = 3 lam/4` this is
`H² = lam/3 + (lam/3) A²/a³`. -/
theorem flat_solution_friedmann (A w t : ℝ) :
    (A * (Real.cosh (w * t) * w))^2 = w^2 * ((A * Real.sinh (w * t))^2 + A^2) := by
  linear_combination (A^2 * w^2) * Real.cosh_sq (w * t)

/-- (b) With `a³ = y²`, its first derivative `3 a² ȧ = 2 y ẏ` and its second,
`a² ä = (2/3) y ÿ − (2/9) ẏ²`. -/
theorem flat_acceleration (a v acc y yd ydd : ℝ) (ha : a ≠ 0) (h0 : a^3 = y^2)
    (h1 : 3*a^2*v = 2*y*yd) (h2 : 3*(2*a*v^2 + a^2*acc) = 2*(yd^2 + y*ydd)) :
    a^2*acc = 2/3*y*ydd - 2/9*yd^2 := by
  have h3 : a^3*(9*a*v^2 - 4*yd^2) = 0 := by
    linear_combination (3*a^2*v + 2*y*yd) * h1 - (4*yd^2) * h0
  have h4 : 9*a*v^2 - 4*yd^2 = 0 := by
    rcases mul_eq_zero.mp h3 with h | h
    · exact absurd h (pow_ne_zero 3 ha)
    · exact h
  linear_combination (1/3 : ℝ) * h2 - (2/9 : ℝ) * h4

/-- (b) On the flat solution, `y = A s` with `s = sinh (w t)`, `ẏ² = w² (y² + A²)` and
`ÿ = w² y`: the integrand `a² ä` is `−(2/9) w² A² (1 − 2 sinh²)`. -/
theorem flat_ricci_integrand (A w s y yd2 ydd : ℝ) (hy : y = A*s) (h1 : yd2 = w^2*(y^2 + A^2))
    (h2 : ydd = w^2*y) : 2/3*y*ydd - 2/9*yd2 = -(2/9*w^2*A^2)*(1 - 2*s^2) := by
  rw [h2, h1, hy]
  ring

/-- (b) The same integrand from the rule itself: with `ρ_m a³ = ρ_Λ A³` and `a³ = A³ sinh²`,
`(ρ_m/2 − ρ_Λ) a³ = (ρ_Λ A³/2)(1 − 2 sinh²)`. -/
theorem ball_integrand (rm rl a3 A3 s : ℝ) (hm : rm * a3 = rl * A3) (ha : a3 = A3 * s^2) :
    (rm/2 - rl) * a3 = (rl * A3 / 2) * (1 - 2 * s^2) := by
  linear_combination (1/2 : ℝ) * hm - rl * ha

/-- A primitive of `1 − 2 sinh²`. -/
def ballPrimitive (x : ℝ) : ℝ := 2*x - Real.sinh x * Real.cosh x

theorem ballPrimitive_derivative (x : ℝ) :
    HasDerivAt ballPrimitive (1 - 2 * Real.sinh x ^ 2) x := by
  have h1 : HasDerivAt (fun y : ℝ => 2*y) 2 x := by
    simpa using (hasDerivAt_id' x).const_mul (2:ℝ)
  have h : HasDerivAt (fun y => 2*y - Real.sinh y * Real.cosh y)
      (2 - (Real.cosh x * Real.cosh x + Real.sinh x * Real.sinh x)) x :=
    h1.sub ((Real.hasDerivAt_sinh x).mul (Real.hasDerivAt_cosh x))
  have e : 1 - 2 * Real.sinh x ^ 2
      = 2 - (Real.cosh x * Real.cosh x + Real.sinh x * Real.sinh x) := by
    linear_combination Real.cosh_sq x
  rw [e]
  exact h

/-- (b) The four-volume of a comoving ball from the start of the expansion to `T = w t`:
`∫₀ᵀ (1 − 2 sinh²) = 2T − sinh(2T)/2`. -/
theorem ball_condition_integral (T : ℝ) :
    (∫ x in (0:ℝ)..T, (1 - 2 * Real.sinh x ^ 2)) = 2*T - Real.sinh (2*T)/2 := by
  have hc : Continuous (fun x : ℝ => 1 - 2 * Real.sinh x ^ 2) :=
    continuous_const.sub (continuous_const.mul (Real.continuous_sinh.pow 2))
  rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun x _ => ballPrimitive_derivative x)
    (hc.intervalIntegrable 0 T)]
  unfold ballPrimitive
  rw [Real.sinh_zero, Real.sinh_two_mul]
  ring

/-- (b) The rule holds for the ball exactly when `sinh 2T = 4T`. -/
theorem ball_condition_iff (T : ℝ) :
    (∫ x in (0:ℝ)..T, (1 - 2 * Real.sinh x ^ 2)) = 0 ↔ Real.sinh (2*T) = 4*T := by
  rw [ball_condition_integral]
  constructor <;> intro h <;> linarith

/-- (b) Two positive roots of `sinh u = 2u` would give two points with `cosh = 2` (Rolle). -/
theorem root_unique_aux (u v : ℝ) (hu : 0 < u) (huv : u < v) (h1 : Real.sinh u = 2*u)
    (h2 : Real.sinh v = 2*v) : False := by
  have hd : ∀ x : ℝ, HasDerivAt (fun y => Real.sinh y - 2*y) (Real.cosh x - 2) x := fun x => by
    have hl : HasDerivAt (fun y : ℝ => 2*y) 2 x := by
      simpa using (hasDerivAt_id' x).const_mul (2:ℝ)
    exact (Real.hasDerivAt_sinh x).sub hl
  have hcont : Continuous (fun y : ℝ => Real.sinh y - 2*y) :=
    Real.continuous_sinh.sub (continuous_const.mul continuous_id)
  have hf0 : (fun y : ℝ => Real.sinh y - 2*y) 0 = (fun y : ℝ => Real.sinh y - 2*y) u := by
    simp [Real.sinh_zero, h1]
  have hfu : (fun y : ℝ => Real.sinh y - 2*y) u = (fun y : ℝ => Real.sinh y - 2*y) v := by
    simp [h1, h2]
  obtain ⟨c1, hc1, e1⟩ := exists_hasDerivAt_eq_zero (f := fun y : ℝ => Real.sinh y - 2*y)
    (f' := fun x : ℝ => Real.cosh x - 2) hu hcont.continuousOn hf0 (fun x _ => hd x)
  obtain ⟨c2, hc2, e2⟩ := exists_hasDerivAt_eq_zero (f := fun y : ℝ => Real.sinh y - 2*y)
    (f' := fun x : ℝ => Real.cosh x - 2) huv hcont.continuousOn hfu (fun x _ => hd x)
  have e1' : Real.cosh c1 - 2 = 0 := e1
  have e2' : Real.cosh c2 - 2 = 0 := e2
  have hpos1 : 0 < c1 := hc1.1
  have hlt : c1 < c2 := lt_trans hc1.2 hc2.1
  have hcosh : Real.cosh c1 < Real.cosh c2 := by
    rw [Real.cosh_lt_cosh, abs_of_pos hpos1, abs_of_pos (lt_trans hpos1 hlt)]
    exact hlt
  linarith

/-- (b) The condition `sinh 2T = 4T` has at most one positive root. -/
theorem root_unique (x y : ℝ) (hx : 0 < x) (hy : 0 < y) (h1 : Real.sinh (2*x) = 4*x)
    (h2 : Real.sinh (2*y) = 4*y) : x = y := by
  rcases lt_trichotomy x y with h | h | h
  · exact (root_unique_aux (2*x) (2*y) (by linarith) (by linarith) (by linarith)
      (by linarith)).elim
  · exact h
  · exact (root_unique_aux (2*y) (2*x) (by linarith) (by linarith) (by linarith)
      (by linarith)).elim

/-- (b) It has one between `1/2` and `3/2`: `sinh 1 < 2` and `sinh 3 > 6`, from `x + 1 ≤ exp x`
at `−1/2` and at `1/4`. -/
theorem root_exists : ∃ T : ℝ, 1/2 < T ∧ T < 3/2 ∧ Real.sinh (2*T) = 4*T := by
  have hm : (1/2 : ℝ) ≤ Real.exp (-(1/2)) := by
    have h := Real.add_one_le_exp (-(1/2) : ℝ)
    linarith
  have hprod : Real.exp (1/2) * Real.exp (-(1/2)) = 1 := by
    rw [← Real.exp_add]
    simp
  have hhalf : Real.exp (1/2) ≤ 2 := by
    have h := mul_le_mul_of_nonneg_left hm (Real.exp_pos (1/2)).le
    linarith
  have he1 : Real.exp 1 = Real.exp (1/2) * Real.exp (1/2) := by
    rw [← Real.exp_add]
    norm_num
  have he1_le : Real.exp 1 ≤ 4 := by
    rw [he1]
    nlinarith [Real.exp_pos (1/2)]
  have hq : (5/4 : ℝ) ≤ Real.exp (1/4) := by
    have h := Real.add_one_le_exp (1/4 : ℝ)
    linarith
  have hq2 : (25/16 : ℝ) ≤ Real.exp (1/4) * Real.exp (1/4) := by nlinarith
  have he1q : Real.exp 1 = Real.exp (1/4) * Real.exp (1/4) * (Real.exp (1/4) * Real.exp (1/4)) := by
    rw [← Real.exp_add, ← Real.exp_add]
    norm_num
  have he1_ge : (2.44 : ℝ) ≤ Real.exp 1 := by
    rw [he1q]
    nlinarith
  have he3 : Real.exp 3 = Real.exp 1 * Real.exp 1 * Real.exp 1 := by
    rw [← Real.exp_add, ← Real.exp_add]
    norm_num
  have hsq_ge : (5.95 : ℝ) ≤ Real.exp 1 * Real.exp 1 := by nlinarith
  have hcube : (13 : ℝ) < Real.exp 1 * Real.exp 1 * Real.exp 1 := by nlinarith
  have hneg3 : Real.exp (-3) < 1 := by
    have h : Real.exp (-3) < Real.exp 0 := Real.exp_lt_exp.mpr (by norm_num)
    rwa [Real.exp_zero] at h
  have hf1 : Real.sinh 1 - 2*1 < 0 := by
    rw [Real.sinh_eq]
    linarith [Real.exp_pos (-1)]
  have hf3 : 0 < Real.sinh 3 - 2*3 := by
    rw [Real.sinh_eq, he3]
    linarith
  have hcont : Continuous (fun y : ℝ => Real.sinh y - 2*y) :=
    Real.continuous_sinh.sub (continuous_const.mul continuous_id)
  have hmem : (0:ℝ) ∈ Set.Icc ((fun y : ℝ => Real.sinh y - 2*y) 1)
      ((fun y : ℝ => Real.sinh y - 2*y) 3) := ⟨hf1.le, hf3.le⟩
  obtain ⟨u, hu, hfu⟩ := intermediate_value_Icc (by norm_num : (1:ℝ) ≤ 3) hcont.continuousOn hmem
  have hfu' : Real.sinh u - 2*u = 0 := hfu
  have hu1 : u ≠ 1 := by
    intro h
    rw [h] at hfu'
    linarith
  have hu3 : u ≠ 3 := by
    intro h
    rw [h] at hfu'
    linarith
  have hlow : 1 < u := lt_of_le_of_ne hu.1 (Ne.symm hu1)
  have hhigh : u < 3 := lt_of_le_of_ne hu.2 hu3
  refine ⟨u/2, by linarith, by linarith, ?_⟩
  have e : 2*(u/2) = u := by ring
  rw [e]
  linarith

/-- (b) The fraction of the constant at entry: `1/(1 + ρ_m/ρ_Λ) = tanh² T`. -/
theorem entry_fraction (T : ℝ) (hT : Real.sinh T ≠ 0) :
    1/(1 + 1/(Real.sinh T)^2) = (Real.tanh T)^2 := by
  have hs2 : (Real.sinh T)^2 ≠ 0 := pow_ne_zero 2 hT
  have key : 1 + 1/(Real.sinh T)^2 = ((Real.sinh T)^2 + 1)/(Real.sinh T)^2 := by
    rw [add_div, div_self hs2]
  rw [key, one_div, inv_div, Real.tanh_eq_sinh_div_cosh, div_pow, Real.cosh_sq]

/-- (b) The time of entry: `T = (3/2) √(lam/3) t` gives `lam t² = 4T²/3`. -/
theorem entry_time (lam t T : ℝ) (hl : 0 ≤ lam) (h : T = 3/2 * Real.sqrt (lam/3) * t) :
    lam * t^2 = 4 * T^2 / 3 := by
  have hs : Real.sqrt (lam/3) ^ 2 = lam/3 := Real.sq_sqrt (div_nonneg hl (by norm_num))
  rw [h]
  linear_combination (-3 * t^2) * hs

/-- (c) On solutions `R = 4 lam + k (ρ − 3p)`. With the on-shell matter Lagrangian `−ρ` the
action density is `(lam − (k/2)(ρ + 3p))/k`. -/
theorem action_density_minus_rho (R lam k rho p : ℝ) (hk : k ≠ 0)
    (hR : R = 4*lam + k*(rho - 3*p)) :
    (R - 2*lam)/(2*k) - rho = (lam - k/2*(rho + 3*p))/k := by
  rw [hR]
  field_simp
  ring

/-- (c) With the on-shell matter Lagrangian `p` it is `(lam + (k/2)(ρ − p))/k`. -/
theorem action_density_pressure (R lam k rho p : ℝ) (hk : k ≠ 0)
    (hR : R = 4*lam + k*(rho - 3*p)) :
    (R - 2*lam)/(2*k) + p = (lam + k/2*(rho - p))/k := by
  rw [hR]
  field_simp
  ring

/-- (c) Zero action with `−ρ`: `lam = (k/2)⟨ρ + 3p⟩`, with `V` the four-volume and `Mrho`, `Mp`
the integrals of density and pressure. -/
theorem zero_action_minus_rho (lam k V Mrho Mp : ℝ) (hV : V ≠ 0)
    (h : lam*V - k/2*(Mrho + 3*Mp) = 0) : lam = k/2*((Mrho + 3*Mp)/V) := by
  have h1 : lam*V = k/2*(Mrho + 3*Mp) := by linarith
  rw [← mul_div_assoc]
  exact eq_div_of_mul_eq hV h1

/-- (c) Zero action with `p`: `lam = −(k/2)⟨ρ − p⟩`, negative for pressureless matter. -/
theorem zero_action_pressure (lam k V Mrho Mp : ℝ) (hk : 0 < k) (hV : 0 < V)
    (h : lam*V + k/2*(Mrho - Mp) = 0) :
    lam = -(k/2*((Mrho - Mp)/V)) ∧ (Mp = 0 → 0 < Mrho → lam < 0) := by
  have hV' : V ≠ 0 := hV.ne'
  have h1 : lam*V = -(k/2*(Mrho - Mp)) := by linarith
  have h2 : lam = -(k/2*(Mrho - Mp))/V := eq_div_of_mul_eq hV' h1
  refine ⟨?_, ?_⟩
  · rw [h2]
    ring
  · intro hp hr
    by_contra hcon
    have h4 : 0 ≤ lam*V := mul_nonneg (not_lt.mp hcon) hV.le
    have h5 : 0 < k/2*(Mrho - Mp) := by
      rw [hp, sub_zero]
      exact mul_pos (by linarith) hr
    linarith

/-- (d) A constant vacuum energy `rv` drops out: if `lam/k` is half the average of `ρ + 3p`
with `ρ = rx + rv` and `p = px − rv`, then `lam/k + rv` is half the average of `rx + 3 px`. -/
theorem vacuum_cancels (lamk rx px rv : ℝ) (h : lamk = ((rx + rv) + 3*(px - rv))/2) :
    lamk + rv = (rx + 3*px)/2 := by
  linarith

end ZeroActionBoundary
